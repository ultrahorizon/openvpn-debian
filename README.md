# OpenVPN (Debian) with DPI Evasion

- This is a fork of [OpenVPN (Debian)](https://salsa.debian.org/debian/openvpn) - a secure tunneling daemon.
- This fork contains modifications to OpenVPN that assist with evading detection in DPI censored networks.
- This repository is a direct representation of the `openvpn-uh` package available from the [Ultra Horizon PPA](https://launchpad.net/~ultrahorizon/+archive/ubuntu/ppa).
- `openvpn-uh` provides, conflicts with and replaces the distribution's `openvpn` package, so installing it swaps out `openvpn` and later Ubuntu updates to `openvpn` are not installed over it. (Up to 2.6.12 this package was called `openvpn`.)
- This version of OpenVPN is used within UH VPN Server, available from [UH VPN](https://uh-vpn.com).

### Install via apt

```bash
sudo add-apt-repository ppa:ultrahorizon/ppa
sudo apt-get update
sudo apt-get install openvpn-uh
```

### Upgrading from `openvpn` 2.6.12 or earlier

- Run `sudo apt-get install openvpn-uh`. apt removes `openvpn` and installs `openvpn-uh` in one step; the files in `/etc` are kept.
- If `openvpn` is on hold (`apt-mark showhold`), run `sudo apt-mark unhold openvpn` first, or apt refuses the swap.
- Running OpenVPN processes keep the old binary until they restart. On Ubuntu, `needrestart` usually restarts services that use it straight away.
- `openvpn` is left in the `rc` (config files) state. Don't purge it: its purge script disables `openvpn.service` and the `/etc/init.d/openvpn` links, which now belong to `openvpn-uh`.

### Enabling DPI Evasion

- Include the directive `uh-xor k` within your OpenVPN config file, where `k` is an even length hex string that will be used as an obfuscation key. 
- This directive must be present on the client and server. 
- Data channel offload (DCO) is turned off automatically when `uh-xor` is set, because the kernel would otherwise send data packets without the XOR. 
- The directive will obfuscate the OpenVPN connection allowing for VPN connectivity in censored networks. 
- There is no upper or lower bound set for the length of the XOR key. However, it is advised that one chooses an appropriate length that will provide sufficient entropy for XOR'ing a buffer e.g. 256 bits (64 hex characters) is adequate for obfuscation purposes.
- When the key is shorter than the buffer in length, the XOR operation will applied along the entire buffer modulo the key length to ensure complete coverage.

### Build & Install Locally

Ensure the following build tools are installed:
`autoconf`, `automake` and `libtool`

Ensure the following library dependencies are met:
`openssl`, `libssl-dev`, `liblz4-1`, `liblz4-dev`, `liblzo2-2`, `liblzo2-dev`, `libpam0g`, `libpam0g-dev`

Build OpenVPN:
```bash
autoreconf -vi
./configure
make
make install
```

Check Installation:
```bash
make check
```

**It is crucial that `make check` is executed in order to verify that the underlying cryptographic operations of OpenVPN are sound.**

### Build the Debian package

The changes to the upstream source are kept directly in the tree. `debian/source/options` tells `dpkg-source` to collect them into a single patch, `debian/patches/debian-changes`, when the source package is built. That file is generated; don't commit it.

1. Put the upstream release tarball next to the tree as `openvpn-uh_<version>.orig.tar.gz` (for example from https://swupdate.openvpn.org/community/releases/, checking its signature).
2. Set the series in `debian/changelog`. Launchpad takes one series per upload, so give each series its own version, for example `2.6.23-0uh1~noble1`. Only noble is built and tested; older series would at least need `systemd-dev` replaced in `Build-Depends`.
3. Build and sign the source package with `debuild -S -sa`, then upload it with `dput ppa:ultrahorizon/ppa ../openvpn-uh_<version>_source.changes`.

### Contributions

To make contributions:

1. Fork the repo
2. Make changes to your local repo
3. Create a PR back to the master branch of this repo for review.

