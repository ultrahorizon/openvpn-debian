# Ultra Horizon OpenVPN for Ubuntu

Ultra Horizon’s OpenVPN package supports the optional `uh-xor` setting used by UH VPN. It installs as `openvpn` and uses the usual OpenVPN configuration files and services.

## Install on Ubuntu

Check that the Ultra Horizon PPA has a published `openvpn` package for your Ubuntu release and architecture. [Available packages](https://launchpad.net/~ultrahorizon/+archive/ubuntu/ppa/+packages)

Install the APT preference so upgrades keep using the PPA for `openvpn`.

```sh
sudo apt update
sudo apt install ca-certificates curl software-properties-common
curl -fsSLo uh-openvpn.pref https://raw.githubusercontent.com/ultrahorizon/openvpn-debian/master/debian/uh-openvpn.pref &&
  sudo install -m 0644 uh-openvpn.pref /etc/apt/preferences.d/uh-openvpn
sudo add-apt-repository ppa:ultrahorizon/ppa
sudo apt update
apt-cache policy openvpn
```

Check that the candidate version comes from `ultrahorizon/ppa` at priority `999`. If you previously held the package, run `sudo apt-mark unhold openvpn` before installing.

```sh
sudo apt install openvpn
```

Existing UH installations upgrade in place. To switch from a newer Ubuntu package, replace `VERSION` in `sudo apt install openvpn=VERSION` with the exact PPA version shown by `apt-cache policy openvpn`. For automatic updates through `unattended-upgrades`, include the PPA in its allowed origins.

OpenVPN 2.7 disables the legacy `secret` static-key mode by default. If your profile uses `secret`, migrate both peers to TLS before upgrading. Servers that rely on the old IPv4 `net30` address layout should set `topology net30` explicitly. [Package upgrade notes](debian/NEWS)

## Connect with a VPN profile

Open a terminal in the directory containing the `.ovpn` profile from your VPN administrator. Replace `client.ovpn` with your profile’s filename.

```sh
sudo openvpn --config client.ovpn
```

Look for `Initialization Sequence Completed` in the output. Leave the command running while connected and press Ctrl+C to disconnect.

## Configure UH-XOR

If your administrator supplied a profile containing `uh-xor`, use it as provided. When configuring both ends yourself, use the same mask on the client and server. Each pair of hexadecimal digits represents one byte. This example sets a four-byte mask.

```text
uh-xor 0123abcd
```

OpenVPN automatically disables data channel offload (DCO) when a profile uses UH-XOR.
