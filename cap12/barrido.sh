#!/bin/bash
# barrido.sh - descubre hosts vivos en una red /24 usando ping
# Uso: ./barrido.sh 192.168.56

if [ $# -ne 1 ]; then
    echo "Uso: $0 <tres primeros octetos, ej: 192.168.56>"
    exit 1
fi

red="$1"
echo "[*] Barriendo $red.1 - $red.254"

for host in $(seq 1 254); do
    ip="$red.$host"
    ping -c 1 -W 1 "$ip" > /dev/null 2>&1 && echo "[+] $ip está vivo" &
done
wait
echo "[*] Listo"
