FROM php:8.3-cli-alpine AS compiler
RUN apk add --no-cache build-base
COPY getflag.c /build/getflag.c
RUN cc -Os -s -o /getflag /build/getflag.c

FROM php:8.3-cli-alpine
WORKDIR /app
COPY public/ /app/public/
COPY --from=compiler /getflag /usr/local/bin/getflag
RUN mkdir -p /app/runtime && chmod 0111 /usr/local/bin/getflag && chmod 0555 /app /app/public /app/public/pages /app/public/assets && chmod 0444 /app/public/*.php /app/public/pages/*.php /app/public/assets/*
USER 10001:10001
EXPOSE 8080
CMD ["php", "-S", "0.0.0.0:8080", "-t", "/app/public"]
