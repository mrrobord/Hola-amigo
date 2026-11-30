#!/bin/bash
# backup nocturno - NO TOCAR
DB_PASSWORD="RootDelServer"
mysqldump -u root -p"$DB_PASSWORD" clientes > /backups/clientes.sql
