#!/usr/bin/env python3
"""escaner.py - escáner de puertos TCP con captura de banners.
Uso: python3 escaner.py <ip> [puerto_inicial] [puerto_final]
Solo para sistemas propios o con autorización por escrito."""

import socket
import sys
from concurrent.futures import ThreadPoolExecutor

TIEMPO_ESPERA = 1.0  # segundos


def obtener_banner(conexion, puerto):
    """Intenta leer el saludo del servicio. Si no saluda solo, le habla en HTTP."""
    try:
        return conexion.recv(1024).decode(errors="replace").strip()
    except socket.timeout:
        pass
    try:
        conexion.sendall(b"HEAD / HTTP/1.0\r\n\r\n")
        respuesta = conexion.recv(1024).decode(errors="replace")
        for linea in respuesta.splitlines():
            if linea.lower().startswith("server:"):
                return linea.strip()
        return respuesta.splitlines()[0] if respuesta else ""
    except (socket.timeout, OSError):
        return ""


def probar_puerto(ip, puerto):
    """Devuelve (puerto, banner) si está abierto, None si no."""
    try:
        with socket.create_connection((ip, puerto), timeout=TIEMPO_ESPERA) as conexion:
            conexion.settimeout(TIEMPO_ESPERA)
            return puerto, obtener_banner(conexion, puerto)
    except (socket.timeout, ConnectionRefusedError, OSError):
        return None


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    ip = sys.argv[1]
    inicio = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    fin = int(sys.argv[3]) if len(sys.argv) > 3 else 1024

    print(f"[*] Escaneando {ip}, puertos {inicio}-{fin}")
    with ThreadPoolExecutor(max_workers=100) as hilos:
        resultados = hilos.map(lambda p: probar_puerto(ip, p), range(inicio, fin + 1))

    abiertos = [r for r in resultados if r]
    for puerto, banner in abiertos:
        print(f"[+] {puerto}/tcp abierto  {banner}")
    print(f"[*] {len(abiertos)} puerto(s) abierto(s)")


if __name__ == "__main__":
    main()
