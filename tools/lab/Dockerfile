FROM ubuntu:24.04 AS upstream

ARG OCF_REV=11c055e94252e436e557dbbf7b740ed6f30f57b6
ARG EMULATOR_REV=dc3701974e5c6c921ffda8bbab19028aec10773e
ARG EMULATOR_SHA256=5529ef4412ab54a73fc7dee476bb24ee556d1f3a79bb297304e26ef66a8fe4a4
ARG DEBIAN_FRONTEND=noninteractive

RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates curl git && rm -rf /var/lib/apt/lists/*

RUN git init /ocf && git -C /ocf remote add origin https://github.com/iampaulc/open-camera-firmware.git \
    && git -C /ocf fetch --depth=1 origin "$OCF_REV" \
    && git -C /ocf checkout --detach FETCH_HEAD \
    && test "$(git -C /ocf rev-parse HEAD)" = "$OCF_REV"

# Fetch source metadata only; never fetch companion repositories or input data.
RUN GIT_LFS_SKIP_SMUDGE=1 git init /reference \
    && git -C /reference remote add origin https://github.com/openfugaku/openfugaku-tools.git \
    && git -C /reference fetch --depth=1 origin "$EMULATOR_REV" \
    && GIT_LFS_SKIP_SMUDGE=1 git -C /reference checkout FETCH_HEAD -- catalog/firmware catalog/bodies LICENSE \
    && test "$(git -C /reference rev-parse FETCH_HEAD)" = "$EMULATOR_REV"

RUN curl -fsSL --retry 3 \
    "https://github.com/openfugaku/openfugaku-tools/releases/download/build-${EMULATOR_REV}/fujimod-cli-linux-x64.tar.gz" \
    -o /tmp/emulator.tar.gz \
    && echo "$EMULATOR_SHA256  /tmp/emulator.tar.gz" | sha256sum -c - \
    && mkdir /emulator \
    && tar -xzf /tmp/emulator.tar.gz -C /emulator \
    && test -x /emulator/bin/fujimod-emulator

FROM ubuntu:24.04

ARG DEBIAN_FRONTEND=noninteractive
ENV HOME=/tmp PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs python3 libstdc++6 ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && mkdir -p /firmware /workspace /opt/lab /opt/reference /opt/ocf

COPY --from=upstream /ocf/LICENSE /ocf/package.json /ocf/open-camera-firmware.mjs /ocf/models.json /ocf/keys.json /opt/ocf/
COPY --from=upstream /ocf/brands /opt/ocf/brands
COPY --from=upstream /ocf/lib /opt/ocf/lib
COPY --from=upstream /reference/catalog/firmware /opt/reference/firmware
COPY --from=upstream /reference/catalog/bodies /opt/reference/bodies
COPY --from=upstream /reference/LICENSE /opt/reference/LICENSE
COPY --from=upstream /emulator /opt/emulator
COPY lab.py test_lab.py startup_compare.py test_startup_compare.py /opt/lab/

USER 1000:1000
WORKDIR /workspace
ENTRYPOINT ["python3", "/opt/lab/lab.py"]
