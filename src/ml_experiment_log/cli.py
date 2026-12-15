"""CLI for ml-experiment-log."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from . import __version__
from .core import ExperimentLog


def build_parser():
    p = argparse.ArgumentParser(
        prog="ml-experiment-log", description="Track ML experiments in SQLite."
    )
    sub = p.add_subparsers(dest="command", required=True)
    log = sub.add_parser("log", help="log a run")
    log.add_argument("--db", required=True)
    log.add_argument("--name", required=True)
    log.add_argument("--params", default="{}", help="JSON params object")
    log.add_argument("--metrics", default="{}", help="JSON metrics object")
    log.add_argument("--tags", default="")
    log.add_argument("--artifact", type=Path, default=None)
    best = sub.add_parser("best", help="best run by metric")
    best.add_argument("--db", required=True)
    best.add_argument("--metric", required=True)
    best.add_argument("--mode", choices=["max", "min"], default="max")
    for cmd in (log, best):
        cmd.add_argument("--json", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    log = ExperimentLog(args.db)
    try:
        if args.command == "log":
            tags = [t.strip() for t in args.tags.split(",") if t.strip()]
            run_id = log.log_run(
                args.name,
                params=json.loads(args.params),
                metrics=json.loads(args.metrics),
                tags=tags,
                artifact_path=args.artifact,
            )
            print(json.dumps({"id": run_id}) if args.json else f"id={run_id}")
            return 0
        result = log.best_run(args.metric, mode=args.mode)
        print(json.dumps(result, indent=2) if args.json else result)
        return 0 if result else 1
    finally:
        log.close()


if __name__ == "__main__":
    raise SystemExit(main())
