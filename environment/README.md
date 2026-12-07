# Environment

Needs uv (any recent release) and nothing else; uv fetches CPython 3.13 if it is missing.

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --frozen
cd ..
environment/.venv/bin/python -m pytest -q tests
```

The lockfile is uv.lock. Pins: numpy 2.3.5, pytest 8.4.2. No network access is needed after the sync; the channels are synthetic.
