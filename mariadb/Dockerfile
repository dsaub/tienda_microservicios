FROM mariadb:13

COPY init-databases.sh /usr/local/bin/init-databases.sh
COPY entrypoint.sh /usr/local/bin/mariadb-entrypoint.sh
COPY healthcheck-auth.sh /usr/local/bin/mariadb-healthcheck.sh
RUN chmod +x /usr/local/bin/init-databases.sh /usr/local/bin/mariadb-entrypoint.sh /usr/local/bin/mariadb-healthcheck.sh

ENTRYPOINT ["/usr/local/bin/mariadb-entrypoint.sh"]
CMD ["mariadbd"]
