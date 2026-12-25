FROM python:3.12.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HOME=/tmp

RUN groupadd --gid 1000 kurobako \
    && useradd --uid 1000 --gid 1000 --no-create-home --shell /bin/bash kurobako \
    && mkdir -p /firmware /workspace /opt/kurobako/tests \
    && chown kurobako:kurobako /workspace

COPY tests/smoke_test.py tests/test_firmware_inventory.py /opt/kurobako/tests/
COPY scripts/firmware_inventory.py /opt/kurobako/scripts/

COPY scripts/analyze_components.py /opt/kurobako/scripts/

USER kurobako
WORKDIR /workspace
CMD ["/bin/bash"]
