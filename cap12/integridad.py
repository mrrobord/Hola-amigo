#!/usr/bin/env python3
"""integridad.py - monitor de integridad de archivos.
Uso:
  python3 integridad.py base    <carpeta> <archivo_base.json>
  python3 integridad.py comparar <carpeta> <archivo_base.json>"""

import hashlib
import json
import os
import sys


def hash_archivo(ruta):
    h = hashlib.sha256()
    with open(ruta, "rb") as f:
        for bloque in iter(lambda: f.read(65536), b""):
            h.update(bloque)
    return h.hexdigest()


def foto(carpeta):
    """Devuelve {ruta: {hash, modo, dueño}} de todos los archivos de la carpeta."""
    estado = {}
    for raiz, _, archivos in os.walk(carpeta):
        for nombre in archivos:
            ruta = os.path.join(raiz, nombre)
            try:
                info = os.stat(ruta, follow_symlinks=False)
                estado[ruta] = {
                    "sha256": hash_archivo(ruta),
                    "modo": oct(info.st_mode & 0o7777),
                    "uid": info.st_uid,
                }
            except (PermissionError, FileNotFoundError, OSError):
                continue
    return estado


def main():
    if len(sys.argv) != 4 or sys.argv[1] not in ("base", "comparar"):
        print(__doc__)
        sys.exit(1)
    accion, carpeta, base = sys.argv[1:]

    if accion == "base":
        estado = foto(carpeta)
        with open(base, "w") as f:
            json.dump(estado, f, indent=1)
        print(f"[*] Línea base guardada: {len(estado)} archivos en {base}")
        return

    with open(base) as f:
        antes = json.load(f)
    ahora = foto(carpeta)
    cambios = 0
    for ruta in sorted(set(antes) | set(ahora)):
        if ruta not in antes:
            print(f"[NUEVO]      {ruta}")
        elif ruta not in ahora:
            print(f"[BORRADO]    {ruta}")
        else:
            for campo in ("sha256", "modo", "uid"):
                if antes[ruta][campo] != ahora[ruta][campo]:
                    print(f"[MODIFICADO] {ruta}  ({campo}: {antes[ruta][campo]} -> {ahora[ruta][campo]})")
                    break
            else:
                continue
        cambios += 1
    print(f"[*] {cambios} cambio(s)")
    sys.exit(1 if cambios else 0)


if __name__ == "__main__":
    main()
