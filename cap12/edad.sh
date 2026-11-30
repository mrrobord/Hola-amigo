#!/bin/bash
if [ $# -lt 1 ]; then
    echo "Uso: $0 <número>"
    exit 1
fi

for i in $(seq 1 "$1"); do
    if [ $((i % 2)) -eq 0 ]; then
        echo "$i es par"
    else
        echo "$i es impar"
    fi
done
