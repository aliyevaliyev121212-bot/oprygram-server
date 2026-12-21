# Multi-stage Dockerfile for OpryGram Server (OwpenGram MTProto + Owner & Admin Web Panel)
# Uses native Go cross-compilation on $BUILDPLATFORM so amd64+arm64 builds finish in ~2 minutes.
FROM --platform=$BUILDPLATFORM golang:1.25-bookworm AS builder

WORKDIR /src
ARG UPSTREAM_REPO=https://github.com/owpengram/owpengram-server.git
ARG UPSTREAM_REF=main
ARG TARGETOS=linux
ARG TARGETARCH=amd64

RUN apt-get update && apt-get install -y --no-install-recommends git python3 ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY scripts/rebrand_server.py /tmp/rebrand_server.py

RUN git clone --depth 1 --branch "${UPSTREAM_REF}" "${UPSTREAM_REPO}" /src \
    && python3 /tmp/rebrand_server.py /src

ENV CGO_ENABLED=0
RUN GOOS="${TARGETOS}" GOARCH="${TARGETARCH}" go build -trimpath -ldflags="-s -w" -o /out/telesrv ./cmd/telesrv \
    && GOOS="${TARGETOS}" GOARCH="${TARGETARCH}" go build -trimpath -ldflags="-s -w" -o /out/telesrv-admin ./cmd/telesrv-admin \
    && GOOS="${TARGETOS}" GOARCH="${TARGETARCH}" go build -trimpath -ldflags="-s -w" -o /out/owpengram-ctl ./cmd/owpengram-ctl

FROM debian:bookworm-slim AS runtime

RUN apt-get update && apt-get install -y --no-install-recommends ca-certificates curl openssl tini \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY --from=builder /out/telesrv /app/bin/telesrv
COPY --from=builder /out/telesrv-admin /app/bin/telesrv-admin
COPY --from=builder /out/owpengram-ctl /app/bin/owpengram-ctl
COPY --from=builder /src/deploy/migrations /app/deploy/migrations
COPY --from=builder /src/cmd/telesrv-admin/web/dist /app/cmd/telesrv-admin/web/dist
COPY --from=builder /src/LICENSE /app/LICENSE
COPY entrypoint.sh /app/entrypoint.sh
RUN chmod +x /app/entrypoint.sh /app/bin/* \
    && mkdir -p /data/blobs /data/blob-staging /data/identity /data/logs

VOLUME ["/data"]
# 2398: MTProto + WebSocket + Built-in Web Client
# 2600: OpryGram Owner & Admin Web Panel
EXPOSE 2398 2600

ENTRYPOINT ["/usr/bin/tini", "--", "/app/entrypoint.sh"]
