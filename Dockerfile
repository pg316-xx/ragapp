FROM python:3.9-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    NODE_ENV=test

COPY --from=node:22-slim /usr/local/bin/node /usr/local/bin/node
COPY --from=node:22-slim /usr/local/lib/node_modules /usr/local/lib/node_modules
RUN ln -sf /usr/local/lib/node_modules/npm/bin/npm-cli.js /usr/local/bin/npm && ln -sf /usr/local/lib/node_modules/npm/bin/npx-cli.js /usr/local/bin/npx \
    && apt-get update && apt-get install -y --no-install-recommends git \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --shell /bin/bash tester

WORKDIR /workspace
COPY --chown=tester:tester . /workspace

RUN (if [ -f /workspace/requirements.txt ]; then pip install -r /workspace/requirements.txt; elif [ -f /workspace/pyproject.toml ]; then pip install -e '/workspace[dev]' || pip install '/workspace'; fi) \
    && (cd /workspace/frontend && if [ -f package-lock.json ]; then npm ci --no-audit --no-fund; else npm install --no-audit --no-fund; fi) \
    && pip install pytest \
    && chown -R tester:tester /workspace

USER tester

CMD ["bash", "-lc", "(__agent_rc=0 ; { python -m compileall -q -x '(\\.venv|venv|node_modules|__pycache__|\\.git|\\.next)' .; } || __agent_rc=1 ; { (cd frontend && npx --no-install tsc --noEmit); } || __agent_rc=1 ; exit $__agent_rc) && ({ pytest -q; rc=$?; if [ \"$rc\" -eq 5 ]; then echo \"[agent] No unit tests found; syntax check passed.\"; exit 0; fi; exit \"$rc\"; })"]
