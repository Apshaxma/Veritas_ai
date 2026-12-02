# Contributing
Start with the locked offline environment. Run `uv sync --frozen`, `uv run ruff check .`, `uv run mypy veritas app.py main.py` and `uv run pytest --cov=veritas --cov=app`. Document research changes with per-case evidence and run `uv run python -m scripts.evaluate`. Compare final-set results only after freezing your changes. Keep experimental datasets versioned and record provenance.

Use a local branch for review. Do not publish this upgrade while the credential and rights checklist is open.
