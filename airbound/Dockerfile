# Base images are pinned by digest (multi-arch index), so a re-pointed tag can't change what we build on.
FROM caddy:2.11.9-builder@sha256:409a9e515de42fb07fda78ac23b0c37f75d6a039858c399cad3de5c1c97eeeeb AS caddy-build
RUN xcaddy build \
    --with github.com/caddy-dns/cloudflare@v0.2.4 \
    --with github.com/hslatman/caddy-crowdsec-bouncer/http@v0.15.2 \
    --replace golang.org/x/net=golang.org/x/net@v0.65.0 \
    --replace golang.org/x/crypto=golang.org/x/crypto@v0.62.0 \
    --replace github.com/go-jose/go-jose/v4=github.com/go-jose/go-jose/v4@v4.1.9 \
    --replace github.com/smallstep/certificates=github.com/smallstep/certificates@v0.31.0 \
    --replace github.com/klauspost/compress=github.com/klauspost/compress@v1.21.0 \
    --replace github.com/go-chi/chi/v5=github.com/go-chi/chi/v5@v5.5.0 \
    --replace go.opentelemetry.io/otel=go.opentelemetry.io/otel@v1.48.0 \
    --replace go.opentelemetry.io/otel/trace=go.opentelemetry.io/otel/trace@v1.48.0 \
    --replace go.opentelemetry.io/otel/metric=go.opentelemetry.io/otel/metric@v1.48.0 \
    --replace go.opentelemetry.io/otel/log=go.opentelemetry.io/otel/log@v1.48.0 \
    --replace go.opentelemetry.io/otel/sdk=go.opentelemetry.io/otel/sdk@v1.48.0 \
    --replace go.opentelemetry.io/otel/sdk/log=go.opentelemetry.io/otel/sdk/log@v1.48.0 \
    --replace go.opentelemetry.io/otel/sdk/metric=go.opentelemetry.io/otel/sdk/metric@v1.48.0 \
    --output /usr/bin/caddy

FROM crowdsecurity/crowdsec:v1.8.3@sha256:37c8e8120838a18e1e27e1cd175764018143121972f3934ae801129fcc3c3c42 AS crowdsec

FROM python:3.13.18-alpine3.25@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e AS frpc
ARG BUILD_ARCH=amd64
ARG FRP_VERSION=0.72.1
# frp built from source with the newest Go by .github/workflows/frp.yaml
ARG FRP_RELEASE=frp-v0.72.1-airbound1
RUN case "$BUILD_ARCH" in \
      amd64) ARCH=amd64; SHA=a1e61eb025f67830376dd911790070c290a52ce8285e710459d7d29493963a29 ;; \
      aarch64) ARCH=arm64; SHA=a4c4a4224e18a05047b892121499e0f3a82079cced9e9a772b25e9ae8f6bd29a ;; \
      *) echo "unsupported arch $BUILD_ARCH" && exit 1 ;; \
    esac \
    && wget -q -O /tmp/frp.tgz "https://github.com/oleost/AirBound/releases/download/${FRP_RELEASE}/frp_${FRP_VERSION}_linux_${ARCH}.tar.gz" \
    && echo "$SHA  /tmp/frp.tgz" | sha256sum -c - \
    && tar -xzf /tmp/frp.tgz -C /tmp \
    && mv /tmp/frp_${FRP_VERSION}_linux_${ARCH}/frpc /usr/local/bin/frpc

FROM python:3.13.18-alpine3.25@sha256:2dafa4c95926379dcc636436837cce19e084c7c42cf65f141e011529febca06e
ARG BUILD_VERSION=dev
ENV AIRBOUND_VERSION=$BUILD_VERSION
COPY --from=caddy-build /usr/bin/caddy /usr/local/bin/caddy
COPY --from=frpc /usr/local/bin/frpc /usr/local/bin/frpc
COPY --from=crowdsec /usr/local/bin/crowdsec /usr/local/bin/cscli /usr/local/bin/
COPY --from=crowdsec /staging/etc/crowdsec /etc/crowdsec-default
COPY --from=crowdsec /staging/var/lib/crowdsec /var/lib/crowdsec-default
# Security fixes from Alpine since the base image was built (the Trivy scan checks this).
RUN apk upgrade --no-cache && apk add --no-cache tzdata
COPY requirements.txt /app/requirements.txt
# pip and setuptools are only needed to install; removing them drops their vendored packages from the image.
RUN pip install --no-cache-dir -r /app/requirements.txt && pip uninstall -y pip setuptools
COPY airbound /app/airbound
WORKDIR /app
ENV PYTHONUNBUFFERED=1 \
    XDG_DATA_HOME=/data \
    XDG_CONFIG_HOME=/data
CMD ["python", "-m", "airbound"]
