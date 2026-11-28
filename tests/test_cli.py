import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).parents[1]


def cli(*args):
    return subprocess.run(
        [sys.executable, "-m", "syllabusguard", *args], capture_output=True, text=True, cwd=ROOT
    )


def test_cli_example_and_threshold(tmp_path):
    args = ["analyze", "--syllabus", "examples/syllabus.json", "--material", "examples/notes.md"]
    response = cli(*args)
    assert response.returncode == 0, response.stderr
    assert json.loads(response.stdout)["coverage_percent"] == 75
    assert cli(*args, "--fail-under", "80").returncode == 1
    output = tmp_path / "report.json"
    assert cli(*args, "--output", str(output)).returncode == 0
    assert json.loads(output.read_text())["missing_topics"] == ["cells"]


def test_cli_text_syllabus_and_errors(tmp_path):
    path = tmp_path / "syllabus.txt"
    path.write_text("Photosynthesis")
    result = cli("analyze", "--syllabus", str(path), "--material", "examples/notes.md")
    assert result.returncode == 0
    assert json.loads(result.stdout)["coverage_percent"] == 100
    assert cli("analyze", "--syllabus", "missing.json", "--material", "missing.txt").returncode == 2
    assert "0.1.0" in cli("--version").stdout


@pytest.mark.parametrize("threshold", ["-1", "101", "nan", "inf"])
def test_cli_rejects_bad_threshold(threshold):
    assert (
        cli(
            "analyze",
            "--syllabus",
            "examples/syllabus.json",
            "--material",
            "examples/notes.md",
            "--fail-under",
            threshold,
        ).returncode
        == 2
    )


def test_in_process_cli_output_and_errors(tmp_path, capsys):
    from syllabusguard.cli import main

    args = [
        "analyze",
        "--syllabus",
        str(ROOT / "examples/syllabus.json"),
        "--material",
        str(ROOT / "examples/notes.md"),
    ]
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["coverage_percent"] == 75
    output = tmp_path / "out.json"
    assert main([*args, "--output", str(output), "--fail-under", "90"]) == 1
    assert output.exists()
    syllabus = tmp_path / "topics.txt"
    syllabus.write_text("Photosynthesis")
    assert (
        main(
            ["analyze", "--syllabus", str(syllabus), "--material", str(ROOT / "examples/notes.md")]
        )
        == 0
    )
    assert main(["analyze", "--syllabus", "not-present.json", "--material", "x.txt"]) == 2
    assert "SyllabusGuard:" in capsys.readouterr().err


def test_serve_defaults(monkeypatch):
    import uvicorn

    from syllabusguard.cli import main

    calls = []
    monkeypatch.setattr(uvicorn, "run", lambda *args, **kwargs: calls.append((args, kwargs)))
    assert main(["serve"]) == 0
    assert calls[0][1] == {"host": "127.0.0.1", "port": 8000}
