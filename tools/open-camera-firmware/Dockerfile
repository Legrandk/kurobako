FROM node:22-bookworm-slim AS fetch

ARG OCF_REVISION=11c055e94252e436e557dbbf7b740ed6f30f57b6

RUN apt-get update \
    && apt-get install -y --no-install-recommends git ca-certificates \
    && rm -rf /var/lib/apt/lists/*

RUN git init /src \
    && git -C /src remote add origin https://github.com/iampaulc/open-camera-firmware.git \
    && git -C /src fetch --depth=1 origin "$OCF_REVISION" \
    && git -C /src checkout --detach FETCH_HEAD \
    && test "$(git -C /src rev-parse HEAD)" = "$OCF_REVISION"

FROM node:22-bookworm-slim

ENV HOME=/tmp
WORKDIR /opt/ocf
COPY --from=fetch /src/LICENSE /src/package.json /src/open-camera-firmware.mjs /src/models.json /src/keys.json ./
COPY --from=fetch /src/brands ./brands
COPY --from=fetch /src/lib ./lib
COPY --chmod=0555 entrypoint.sh /usr/local/bin/ocf-entrypoint

USER node
WORKDIR /tmp
ENTRYPOINT ["/usr/local/bin/ocf-entrypoint"]
CMD ["--help"]
