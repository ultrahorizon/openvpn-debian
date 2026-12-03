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

### Build the Noble source package

From a clean checkout on Noble with the package build dependencies installed, supply the upstream release archive and a separate output directory.

```sh
sudo apt-get build-dep .
debian/build-source ../openvpn-2.6.23.tar.gz ../openvpn-upload
```

The helper packages the current commit, verifies the archive against `debian/upstream/release.sha256`, and builds an unsigned source upload in a temporary export. The output includes the original archive and the generated quilt patch in the Debian source archive. To build the binary locally, unpack the generated `.dsc` with `dpkg-source -x` and run `dpkg-buildpackage -b -us -uc` in the extracted directory.

For an upstream update, verify the release signature, update the checked-in hash and bump `debian/changelog`. Track OpenVPN security advisories between releases so managed hosts receive reviewed upstream fixes through the PPA. [OpenVPN release signing instructions](https://openvpn.net/community-docs/sig/) · [OpenVPN security advisories](https://openvpn.net/security-advisories/)

### GitHub Actions and Launchpad

Pull requests targeting `master` and pushes to `master` build the Noble binary from the generated source upload and run tests. Each push builds the tip of that push. The workflow adds `+ci<RUN_NUMBER>.<RUN_ATTEMPT>` to the Debian version in the temporary export and saves the unsigned source and tested binary as workflow artifacts.

On a successful push to `master`, a separate job signs the tested source and submits it to `ppa:ultrahorizon/ppa`. Launchpad builds the published binaries for the architectures enabled on the PPA. Its build and publication status are available on the [PPA package page](https://launchpad.net/~ultrahorizon/+archive/ubuntu/ppa/+packages).

Configure the GitHub Actions environment `launchpad` for deployments from `master`. The signing key's public counterpart must be registered to a Launchpad account with upload rights to the PPA.

| Environment setting | Value |
| --- | --- |
| Secret `PPA_SIGNING_KEY` | ASCII-armored private upload key or signing subkey export |
| Variable `PPA_SIGNING_FINGERPRINT` | Full primary fingerprint of that upload key |
| Secret `PPA_SIGNING_PASSPHRASE` | Passphrase if the exported key is protected |

To rehearse signing with a test key, set the same variables locally and run `debian/upload-ppa --simulate ../openvpn-upload/*_source.changes`. This signs the local artifacts and runs the upload checks. Re-run the entire GitHub workflow to generate a fresh version if a previous version has already been accepted.

### Contributions

To make contributions:

1. Fork the repo
2. Make changes to your local repo
3. Create a PR back to the master branch of this repo for review.

