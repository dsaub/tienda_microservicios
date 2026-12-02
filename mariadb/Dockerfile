FROM golang:1.27.4-alpine AS gosu-builder
RUN apk add --no-cache git
WORKDIR /src
RUN git clone --depth 1 --branch 1.20 https://github.com/tianon/gosu.git . \
 && go get golang.org/x/sys@latest \
 && go mod tidy \
 && CGO_ENABLED=0 go build -trimpath -ldflags '-s -w' -o /out/gosu .

FROM mariadb:13

RUN apt-get update \
 && apt-get upgrade -y --no-install-recommends \
 && rm -rf /var/lib/apt/lists/*

COPY --from=gosu-builder /out/gosu /usr/local/bin/gosu
RUN chmod +x /usr/local/bin/gosu

COPY init-databases.sh /usr/local/bin/init-databases.sh
COPY entrypoint.sh /usr/local/bin/mariadb-entrypoint.sh
COPY healthcheck-auth.sh /usr/local/bin/mariadb-healthcheck.sh
RUN chmod +x /usr/local/bin/init-databases.sh /usr/local/bin/mariadb-entrypoint.sh /usr/local/bin/mariadb-healthcheck.sh

ENTRYPOINT ["/usr/local/bin/mariadb-entrypoint.sh"]
CMD ["mariadbd"]
