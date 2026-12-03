#!/usr/bin/env python3
"""Check the wire format of an unacknowledged, retransmitted UH-XOR packet."""

import os
import socket
import subprocess
import tempfile
from pathlib import Path


def main():
    binary = os.environ.get("openvpn") or str(
        Path(os.environ.get("top_builddir", "..")) / "src/openvpn/openvpn"
    )
    keys = Path(os.environ.get("top_srcdir", "..")) / "sample/sample-keys"
    mask = bytes.fromhex("a5002f")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as peer:
        peer.bind(("127.0.0.1", 0))
        peer.settimeout(10)
        args = [
            binary, "--dev", "null", "--tls-client", "--remote-cert-tls", "server",
            "--proto", "udp4", "--remote", "127.0.0.1", str(peer.getsockname()[1]),
            "--nobind", "--tls-timeout", "1", "--ca", str(keys / "ca.crt"),
            "--cert", str(keys / "client.crt"), "--key", str(keys / "client.key"),
            "--tls-auth", str(keys / "ta.key"), "1", "--auth", "SHA256",
            "--uh-xor", mask.hex(),
        ]
        with tempfile.TemporaryFile(mode="w+") as log:
            with subprocess.Popen(args, stdout=log, stderr=subprocess.STDOUT) as client:
                try:
                    # Send no ACK, so the second datagram reuses the queued packet.
                    for attempt in ("initial", "retransmitted"):
                        packet = peer.recv(2048)
                        decoded = bytes(b ^ mask[i % len(mask)] for i, b in enumerate(packet))
                        # V2 client reset, session ID, SHA256 HMAC, replay ID,
                        # empty ACK list, and reliable packet ID 0.
                        if len(decoded) != 54 or decoded[0] != 7 << 3 or decoded[-5:] != bytes(5):
                            raise AssertionError(f"Invalid {attempt} UH-XOR reset packet")
                except socket.timeout:
                    log.seek(0)
                    raise RuntimeError("Timed out waiting for a reset packet\n" + log.read())
                finally:
                    client.terminate()


if __name__ == "__main__":
    main()
