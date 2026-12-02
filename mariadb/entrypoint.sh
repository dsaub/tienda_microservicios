#!/bin/sh
set -eu

(
  until mariadb --protocol=tcp -h 127.0.0.1 -u root -p"${MARIADB_ROOT_PASSWORD}" -e "SELECT 1" >/dev/null 2>&1; do
    sleep 1
  done
  /usr/local/bin/init-databases.sh
) &

exec docker-entrypoint.sh "$@"
