#!/usr/bin/env python3
"""Exercise OpenVPN packets passing through TCP port sharing and a SOCKS5 UDP relay."""

import os
import select
import socket
import struct
import subprocess
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path


BINARY = os.environ.get("openvpn") or str(
    Path(os.environ.get("top_builddir", "..")) / "src/openvpn/openvpn"
)
KEYS = Path(os.environ.get("top_srcdir", "..")) / "sample/sample-keys"
HOST = "127.0.0.1"
MASK = ["--uh-xor", "a5002f"]


def bound_socket(kind):
    sock = socket.socket(socket.AF_INET, kind)
    sock.bind((HOST, 0))
    sock.settimeout(10)
    if kind == socket.SOCK_STREAM:
        sock.listen()
    return sock


def read_exact(sock, count):
    data = bytearray()
    while len(data) < count:
        chunk = sock.recv(count - len(data))
        if not chunk:
            raise EOFError("connection closed")
        data.extend(chunk)
    return bytes(data)


@contextmanager
def vpn(role, proto, port, extra):
    common = ["--dev", "null", "--ca", str(KEYS / "ca.crt"), "--cert", str(KEYS / f"{role}.crt"),
              "--key", str(KEYS / f"{role}.key"), "--proto", proto, "--verb", "3"]
    if role == "server":
        args = ["--server", "10.33.0.0", "255.255.255.0", "--topology", "subnet", "--dh", "none",
                "--local", HOST, "--port", str(port)]
    else:
        args = ["--client", "--nobind", "--remote", HOST, str(port), "--remote-cert-tls", "server"]
    with tempfile.TemporaryDirectory() as tmp:
        log = Path(tmp) / f"{role}.log"
        with log.open("w") as output, subprocess.Popen(
            [BINARY, *common, *args, *extra], stdout=output, stderr=subprocess.STDOUT
        ) as process:
            try:
                yield log
            except Exception:
                print(log.read_text(), flush=True)
                raise
            finally:
                process.terminate()


def wait_for_vpn(log):
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if "Initialization Sequence Completed" in log.read_text():
            return
        time.sleep(0.05)
    raise TimeoutError(f"{log.name} did not initialize")


def test_port_share(mask):
    with bound_socket(socket.SOCK_STREAM) as reservation:
        port = reservation.getsockname()[1]
    with bound_socket(socket.SOCK_STREAM) as web:
        proxy = ["--port-share", HOST, str(web.getsockname()[1])]
        with vpn("server", "tcp4-server", port, mask + proxy) as server:
            wait_for_vpn(server)
            with vpn("client", "tcp4-client", port, mask) as client:
                wait_for_vpn(client)
            # A foreign protocol must reach the configured service byte for byte.
            request = b"GET / HTTP/1.0\r\n\r\n"
            with socket.create_connection((HOST, port), timeout=10) as browser:
                browser.sendall(request)
                backend, _ = web.accept()
                with backend:
                    backend.settimeout(10)
                    if read_exact(backend, len(request)) != request:
                        raise AssertionError("Port sharing changed the forwarded HTTP request")


def test_socks_udp():
    with bound_socket(socket.SOCK_DGRAM) as reservation:
        server_addr = reservation.getsockname()
    with bound_socket(socket.SOCK_STREAM) as control, bound_socket(socket.SOCK_DGRAM) as relay:
        relay_port = relay.getsockname()[1]
        proxy = ["--socks-proxy", HOST, str(control.getsockname()[1])]
        address = socket.inet_aton(HOST)
        # RFC 1928 UDP header, with the actual VPN peer as destination/source.
        header = b"\x00\x00\x00\x01" + address + struct.pack("!H", server_addr[1])
        with vpn("server", "udp4", server_addr[1], MASK) as server:
            wait_for_vpn(server)
            with vpn("client", "udp4", server_addr[1], MASK + proxy) as client:
                connection, _ = control.accept()
                with connection:
                    connection.settimeout(10)
                    version, nmethods = read_exact(connection, 2)
                    methods = read_exact(connection, nmethods)
                    if version != 5 or 0 not in methods:
                        raise AssertionError("Expected SOCKS5 greeting offering no authentication")
                    connection.sendall(b"\x05\x00")  # no authentication
                    if read_exact(connection, 10) != b"\x05\x03\x00\x01" + bytes(6):
                        raise AssertionError("Unexpected SOCKS5 UDP ASSOCIATE request")
                    connection.sendall(b"\x05\x00\x00\x01" + address + struct.pack("!H", relay_port))
                    client_addr = None
                    deadline = time.monotonic() + 10
                    while time.monotonic() < deadline:
                        if "Initialization Sequence Completed" in client.read_text():
                            return
                        if not select.select([relay], [], [], 0.1)[0]:
                            continue
                        packet, sender = relay.recvfrom(65535)
                        if sender == server_addr:
                            if client_addr is None:
                                raise AssertionError("Relay received a reply before a client packet")
                            relay.sendto(header + packet, client_addr)
                        else:
                            if not packet.startswith(header):
                                raise AssertionError("Incorrect SOCKS5 UDP destination header")
                            client_addr = sender
                            relay.sendto(packet[len(header):], server_addr)
                    raise TimeoutError("VPN handshake through SOCKS5 failed")


if __name__ == "__main__":
    # OpenVPN exits with usage status 1 after printing help.
    help_text = subprocess.run([BINARY, "--help"], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, text=True).stdout
    if "--port-share " in help_text:
        test_port_share([])
        test_port_share(MASK)
    test_socks_udp()
