#!/bin/sh
set -eu

healthcheck.sh --connect --innodb_initialized
mariadb --protocol=tcp -h 127.0.0.1 -u"${AUTH_DB_USER:-auth}" -p"${AUTH_DB_PASSWORD}" -e "SELECT 1" "${AUTH_DB_NAME:-auth}" >/dev/null 2>&1
