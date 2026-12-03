#!/bin/sh
# Exercise the configuration parser without opening a tunnel.
set -eu

openvpn="${openvpn:-${top_builddir:-..}/src/openvpn/openvpn}"

"$openvpn" --uh-xor 00aBfF --show-ciphers >/dev/null
"$openvpn" --config stdin --show-ciphers >/dev/null <<'EOF'
uh-xor 00
<connection>
remote localhost
uh-xor aB00
</connection>
EOF

for directive in 'uh-xor' 'uh-xor ""' 'uh-xor f' 'uh-xor fG' \
                 'uh-xor 0x' 'uh-xor " ab "' 'uh-xor ab cd'; do
    if output=$(printf '%s\n' "$directive" | "$openvpn" --config stdin --show-ciphers 2>&1); then
        echo "Unexpectedly accepted $directive" >&2
        exit 1
    fi
    case "$output" in
        *'--uh-xor requires'*) ;;
        *) echo "Unexpected error for $directive: $output" >&2; exit 1 ;;
    esac
done
