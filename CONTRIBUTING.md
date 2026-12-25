# Contributing to tidyforge

Thanks for helping improve `tidyforge`!

1. Fork the repo and create a branch (`feat/your-change` or `fix/your-bug`).
2. Set up a virtual environment and install dev dependencies:
   ```bash
   python -m venv .venv
   pip install -e ".[ui,dev]"
   ```
3. Make sure linting and tests pass before opening a PR:
   ```bash
   ruff check .
   pytest -v
   ```
4. Open a Pull Request referencing an Issue (`Closes #123`).
