import json

from ml_experiment_log import ExperimentLog, file_sha256
from ml_experiment_log.cli import main


def test_log_and_best(tmp_path):
    log = ExperimentLog(tmp_path / "exp.db")
    artifact = tmp_path / "model.bin"
    artifact.write_bytes(b"weights")
    first = log.log_run(
        "exp1",
        params={"lr": 0.1},
        metrics={"acc": 0.8},
        tags=["baseline"],
        artifact_path=artifact,
        now=1,
    )
    second = log.log_run("exp2", params={"lr": 0.01}, metrics={"acc": 0.9}, now=2)
    assert log.get(first)["artifact_hash"] == file_sha256(artifact)
    assert log.best_run("acc")["id"] == second
    assert log.best_run("acc", mode="min")["id"] == first
    assert len(log.list_runs(tag="baseline")) == 1
    log.close()


def test_cli(tmp_path, capsys):
    db = str(tmp_path / "exp.db")
    assert main(["log", "--db", db, "--name", "r1", "--metrics", '{"acc": 0.5}', "--json"]) == 0
    capsys.readouterr()
    assert main(["best", "--db", db, "--metric", "acc", "--json"]) == 0
    assert json.loads(capsys.readouterr().out)["name"] == "r1"
