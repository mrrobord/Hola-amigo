#!/bin/bash
# Uso: ./top-atacantes.sh archivo_de_log
LOG="${1:-/var/log/auth.log}"
echo "== IP con más intentos fallidos =="
grep "Failed password" "$LOG" | grep -oE "([0-9]{1,3}\.){3}[0-9]{1,3}" | sort | uniq -c | sort -nr | head -n 10
echo
echo "== Logins exitosos =="
grep "Accepted" "$LOG" | awk '{print $1, $2, $3, $9, $11}'
