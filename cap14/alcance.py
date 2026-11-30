#!/usr/bin/env python3
"""alcance.py - expande un alcance (rangos CIDR e IP) restando exclusiones.
Uso: python3 alcance.py incluidos.txt excluidos.txt > objetivos.txt"""
import ipaddress
import sys


def leer(ruta):
    redes = []
    with open(ruta) as f:
        for linea in f:
            linea = linea.split("#")[0].strip()      # permite comentarios
            if linea:
                redes.append(ipaddress.ip_network(linea, strict=False))
    return redes


if len(sys.argv) != 3:
    print(__doc__, file=sys.stderr)
    sys.exit(1)

incluidos, excluidos = leer(sys.argv[1]), leer(sys.argv[2])
objetivos = set()
for red in incluidos:
    hosts = list(red.hosts()) if red.num_addresses > 2 else list(red)
    objetivos.update(hosts)
objetivos = {ip for ip in objetivos if not any(ip in ex for ex in excluidos)}
for ip in sorted(objetivos):
    print(ip)
print(f"[*] {len(objetivos)} objetivos", file=sys.stderr)
