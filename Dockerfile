FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    NODE_ENV=test

COPY --from=node:22-slim /usr/local/bin/node /usr/local/bin/node
COPY --from=node:22-slim /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -sf /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm \
    && ln -sf /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/bash tester

WORKDIR /workspace
COPY --chown=tester:tester . /workspace

RUN if [ -f /workspace/requirements.txt ]; then pip install -r /workspace/requirements.txt; elif [ -f /workspace/pyproject.toml ]; then pip install -e '/workspace[dev]' || pip install '/workspace'; fi \
    && pip install pytest \
    && (cd /workspace/frontend && if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi) \
    && chown -R tester:tester /workspace

USER tester

CMD ["pytest", "-q"]
