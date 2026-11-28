"""Evaluate synthetic behavior fixtures; not a real-world accuracy estimate."""

import json
from collections import defaultdict
from pathlib import Path

from syllabusguard import AnalysisRequest, Syllabus, Topic, analyze

cases = json.loads(Path(__file__).with_name("cases.json").read_text("utf-8"))
groups = defaultdict(lambda: {"passed": 0, "total": 0})
failures = []
for case in cases:
    result = analyze(
        AnalysisRequest(
            syllabus=Syllabus(topics=[Topic(id="t", title=case["topic"])]),
            material=case["material"],
        )
    )
    passed = result.topics[0].status == case["expected_status"]
    groups[case["language"]]["total"] += 1
    groups[case["language"]]["passed"] += int(passed)
    if not passed:
        failures.append(case["id"])
print(
    json.dumps(
        {
            "cases": len(cases),
            "groups": dict(groups),
            "failures": failures,
            "note": "Synthetic behavioral regression fixtures, not educational accuracy.",
        },
        indent=2,
    )
)
raise SystemExit(bool(failures))
