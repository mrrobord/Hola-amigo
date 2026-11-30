#!/usr/bin/env python3
"""analizar_auth.py - analiza un log de autenticación de Linux (formato syslog).
Uso: python3 analizar_auth.py <archivo> [umbral]"""

import re
import sys
from collections import Counter, defaultdict

# Expresiones regulares para cada tipo de línea que nos interesa.
FALLIDO = re.compile(r"Failed password for (?:invalid user )?(?P<usuario>\S+) from (?P<ip>[\d.]+)")
EXITOSO = re.compile(r"Accepted (?P<metodo>\S+) for (?P<usuario>\S+) from (?P<ip>[\d.]+)")
SUDO = re.compile(r"sudo:\s+(?P<usuario>\S+) : .*COMMAND=(?P<comando>.+)$")


def analizar(ruta):
    fallos_ip = Counter()
    fallos_usuario = Counter()
    exitos = []          # (hora, usuario, ip, método)
    sudos = []           # (hora, usuario, comando)

    with open(ruta, encoding="utf-8", errors="replace") as archivo:
        for linea in archivo:
            hora = " ".join(linea.split()[:3])
            if m := FALLIDO.search(linea):
                fallos_ip[m["ip"]] += 1
                fallos_usuario[m["usuario"]] += 1
            elif m := EXITOSO.search(linea):
                exitos.append((hora, m["usuario"], m["ip"], m["metodo"]))
            elif m := SUDO.search(linea):
                sudos.append((hora, m["usuario"], m["comando"].strip()))
    return fallos_ip, fallos_usuario, exitos, sudos


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    umbral = int(sys.argv[2]) if len(sys.argv) > 2 else 5
    fallos_ip, fallos_usuario, exitos, sudos = analizar(sys.argv[1])

    print("== Intentos fallidos por IP ==")
    for ip, n in fallos_ip.most_common():
        marca = "  <-- SUPERA EL UMBRAL" if n >= umbral else ""
        print(f"{n:6}  {ip}{marca}")

    print("\n== Intentos fallidos por usuario ==")
    for usuario, n in fallos_usuario.most_common():
        print(f"{n:6}  {usuario}")

    print("\n== Logins exitosos ==")
    for hora, usuario, ip, metodo in exitos:
        print(f"{hora}  {usuario:10} {ip:16} ({metodo})")

    print("\n== ALERTA: IPs que fallaron y después entraron ==")
    sospechosas = defaultdict(list)
    for hora, usuario, ip, metodo in exitos:
        if ip in fallos_ip:
            sospechosas[ip].append((hora, usuario, fallos_ip[ip]))
    if not sospechosas:
        print("Ninguna.")
    for ip, eventos in sospechosas.items():
        for hora, usuario, n in eventos:
            print(f"[!] {ip} falló {n} vez/veces y entró como '{usuario}' a las {hora}")

    print("\n== Uso de sudo ==")
    for hora, usuario, comando in sudos:
        print(f"{hora}  {usuario:10} {comando}")


if __name__ == "__main__":
    main()
