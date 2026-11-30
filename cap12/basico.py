#!/usr/bin/env python3
# Variables y tipos
nombre = "amigo"
puertos = [22, 80, 443]              # lista
servicio = {22: "ssh", 80: "http"}   # diccionario: clave -> valor

# f-strings: texto con variables adentro
print(f"Hola, {nombre}")

# bucle y condición
for p in puertos:
    if p in servicio:
        print(f"{p}/tcp -> {servicio[p]}")
    else:
        print(f"{p}/tcp -> desconocido")

# función
def es_privilegiado(puerto):
    """Los puertos menores a 1024 requieren root para escuchar en Linux."""
    return puerto < 1024

print(es_privilegiado(8080))
