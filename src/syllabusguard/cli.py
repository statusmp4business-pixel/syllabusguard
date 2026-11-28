"""Command-line entry point; JSON to stdout, diagnostics to stderr."""

import argparse
import json
import math
import sys
from pathlib import Path

from pydantic import ValidationError

from .documents import MAX_FILE_BYTES, DocumentError, read_document, syllabus_from_text
from .engine import analyze
from .models import AnalysisRequest, Syllabus


def percentage(value):
    number = float(value)
    if not math.isfinite(number) or not 0 <= number <= 100:
        raise argparse.ArgumentTypeError("Must be between 0 and 100")
    return number


def main(argv=None):
    parser = argparse.ArgumentParser(prog="syllabusguard", description=__doc__)
    parser.add_argument("--version", action="version", version="SyllabusGuard 0.1.0")
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("analyze", help="Compare syllabus topics with study material")
    check.add_argument("--syllabus", type=Path, required=True)
    check.add_argument("--material", type=Path, required=True)
    check.add_argument("--output", type=Path)
    check.add_argument("--fail-under", type=percentage, default=0)
    serve = commands.add_parser("serve", help="Serve the local web app and REST API")
    serve.add_argument("--host", default="127.0.0.1")
    serve.add_argument("--port", type=int, default=8000)
    args = parser.parse_args(argv)
    if args.command == "serve":
        try:
            import uvicorn

            import syllabusguard.api  # noqa: F401
        except ImportError:
            parser.exit(2, "Install web dependencies: pip install 'syllabusguard[web]'\n")
        uvicorn.run("syllabusguard.api:app", host=args.host, port=args.port)
        return 0
    try:
        if args.syllabus.suffix.lower() == ".json":
            with args.syllabus.open("rb") as stream:
                data = stream.read(MAX_FILE_BYTES + 1)
            if len(data) > MAX_FILE_BYTES:
                raise DocumentError("Syllabus JSON exceeds 5 MiB")
            syllabus = Syllabus.model_validate_json(data)
        else:
            syllabus = syllabus_from_text(read_document(args.syllabus))
        report = analyze(AnalysisRequest(syllabus=syllabus, material=read_document(args.material)))
        serialized = json.dumps(report.model_dump(), ensure_ascii=False, indent=2) + "\n"
        if args.output:
            args.output.write_text(serialized, encoding="utf-8")
        else:
            print(serialized, end="")
        return 1 if report.coverage_percent < args.fail_under else 0
    except (OSError, DocumentError, ValidationError) as exc:
        print(f"SyllabusGuard: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
