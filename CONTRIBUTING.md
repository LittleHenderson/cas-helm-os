# Contributing

1. Keep all public endpoints strictly zero-leak and fail-closed.
2. Never commit secrets, personal logs, private keys, or `subprocess(..., shell=True)`.
3. Run `pytest -q tests/` and `bandit -r . -x ./tests -ll` before proposing changes.
