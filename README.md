# ml-experiment-log

Lightweight local SQLite experiment tracker logging params, metrics, tags, status, and artifact SHA-256 hashes. Written in Python for classical ML, feature engineering, and model evaluation, it runs locally and its test suite is fully testable offline.

## Problem

Experiment results scattered across notebooks cannot be reproduced or compared. This tracker records every run in local SQLite with best-run queries.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Log two runs and query the best:

```bash
ml-experiment-log log --db experiments.db --name baseline --params '{"lr":0.1}' --metrics '{"acc":0.8}' --tags baseline
```

3. Best run by metric:

```bash
ml-experiment-log best --db experiments.db --metric acc --json
```

## Architecture

Runs store params/metrics as sorted JSON with status and artifact hash (SHA-256 of the model file when provided). `best_run` scans parsed metrics, and tag/status filters narrow listings.

## Usage

```python
from ml_experiment_log import ExperimentLog

log = ExperimentLog("experiments.db")
run_id = log.log_run("baseline", params={"lr": 0.1}, metrics={"acc": 0.8})
```

CLI commands: `log --db DB --name N [--params JSON] [--metrics JSON] [--tags a,b] [--artifact FILE]` and `best --db DB --metric M [--mode max|min]`, each with `--json`.

## License

Apache-2.0. See [LICENSE](LICENSE).
