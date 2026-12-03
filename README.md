# OpenVPN (Debian) with DPI Evasion

- This is a fork of [OpenVPN (Debian)](https://salsa.debian.org/debian/openvpn) - a secure tunneling daemon.
- This fork contains modifications to OpenVPN that assist with evading detection in DPI censored networks.
- Ultra Horizon publishes the source and binary packages as `openvpn` in the [Ultra Horizon PPA](https://launchpad.net/~ultrahorizon/+archive/ubuntu/ppa). The executable is `/usr/sbin/openvpn`.
- This version of OpenVPN is used within UH VPN Server, available from [UH VPN](https://uh-vpn.com).

### Install or upgrade on a managed Ubuntu host

The current build targets Ubuntu 24.04 (Noble). Deploy the preference from this checkout on hosts that require UH-XOR, before installing or upgrading OpenVPN.

```sh
sudo install -m 0644 debian/uh-openvpn.pref /etc/apt/preferences.d/uh-openvpn
sudo add-apt-repository ppa:ultrahorizon/ppa
sudo apt-get update
apt-cache policy openvpn
```

Check that the candidate comes from the Ultra Horizon PPA with priority 999. Then run `sudo apt-get install openvpn`. Existing UH installations upgrade in place with the same package name, configuration paths and service units. If the package was held, run `sudo apt-mark unhold openvpn` after setting the preference and checking the candidate.

The preference applies to `openvpn` alone and excludes other archives for that package. An already-installed newer Ubuntu version can require an explicit one-time downgrade. Select the exact UH version shown by `apt-cache policy openvpn` when planning that migration. Hosts using unattended-upgrades also need the PPA in their allowed origins to install UH updates automatically.

### Configure UH-XOR

Set `uh-xor HEX` with the same mask on both peers. Supply exactly one nonempty argument made of hexadecimal byte pairs. For example, a 32-byte mask uses 64 hex characters. Zero bytes and either letter case are supported. The mask repeats across the packet. When any connection profile uses a mask, OpenVPN automatically disables data channel offload (DCO) so the socket code handles the packets.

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

1. Put the upstream release tarball next to the tree as `openvpn_<version>.orig.tar.gz` (for example from https://swupdate.openvpn.org/community/releases/, checking its signature).
2. Set the series in `debian/changelog`. Launchpad takes one series per upload, so give each series its own version, for example `2.6.23-0uh1~noble1`. Only noble is built and tested; older series would at least need `systemd-dev` replaced in `Build-Depends`.
3. Build and sign the source package with `debuild -S -sa`, then upload it with `dput ppa:ultrahorizon/ppa ../openvpn_<version>_source.changes`.

### Contributions

To make contributions:

1. Fork the repo
2. Make changes to your local repo
3. Create a PR back to the master branch of this repo for review.

