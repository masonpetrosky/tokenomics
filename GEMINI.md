# Tokenomics Workspace Rules

- **Always commit and push after making changes:** Whenever you modify code, data, docs, or outputs in this repository, rebuild affected outputs (`python run_all.py`), commit the changes with a clear message, and push to `origin/main` without waiting to be asked.
- **No double-counted prompt caching:** Benchmark cost estimates already reflect prompt caching; do not add a separate prompt-caching discount layer.
