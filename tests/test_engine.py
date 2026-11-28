import json
from pathlib import Path

import pytest
from pydantic import ValidationError

from syllabusguard import AnalysisRequest, Syllabus, Topic, analyze
from syllabusguard.engine import normalize


def report(title, material, **kwargs):
    return analyze(
        AnalysisRequest(
            syllabus=Syllabus(topics=[Topic(id="t", title=title, **kwargs)]), material=material
        )
    )


@pytest.mark.parametrize(
    ("title", "material"),
    [
        ("Photosynthesis", "Plants use PHOTOSYNTHESIS!"),
        ("Photosynthesis", "പ്രകാശസംശ്ലേഷണം"),
        ("Photosynthesis", "प्रकाश संश्लेषण"),
        ("കോശവിഭജനം", "Cell division produces new cells"),
        ("गुरुत्वाकर्षण", "Gravity attracts masses."),
        ("Chemical bonding", "रासायनिक बंधन"),
        ("Custom lesson", "A teacher's preferred phrase"),
    ],
)
def test_exact_multilingual_and_custom_alias(title, material):
    aliases = ["teacher's preferred phrase"] if title == "Custom lesson" else []
    result = report(title, material, aliases=aliases)
    assert result.coverage_percent == 100
    assert result.topics[0].evidence.matched_alias


def test_word_boundaries_partial_and_missing():
    assert report("cell", "cellular").topics[0].status == "missing"
    assert (
        report("atomic structure", "Atomic theory describes matter").topics[0].status == "partial"
    )
    assert (
        report("atomic structure", "Structure of an atomic nucleus").topics[0].status == "partial"
    )
    assert report("photosynthesis", "This is a lesson about history").topics[0].evidence is None


def test_weights_prerequisites_and_references():
    request = AnalysisRequest(
        syllabus=Syllabus(
            topics=[
                Topic(id="a", title="Cell division", weight=1),
                Topic(id="b", title="Photosynthesis", weight=3, prerequisites=["a"]),
            ]
        ),
        material="Photosynthesis",
    )
    result = analyze(request)
    assert result.coverage_percent == 75
    assert result.missing_topics == ["a"]
    assert result.knowledge_gaps == ["a", "b"]
    assert result.topics[1].unmet_prerequisites == ["a"]
    assert result.topics[1].references[0].id == "openstax-biology-2e"
    assert report("Unknown topic", "Unknown topic").topics[0].references == []


def test_reference_copies_do_not_mutate_catalog():
    result = report("photosynthesis", "photosynthesis")
    result.topics[0].references[0].title = "Changed"
    assert report("photosynthesis", "photosynthesis").topics[0].references[0].title == "Biology 2e"


def test_normalization_preserves_indic_marks():
    assert normalize("प्रकाश संश्लेषण") == "प्रकाश संश्लेषण"
    assert normalize("പ്രകാശസംശ്ലേഷണം") == "പ്രകാശസംശ്ലേഷണം"
    assert normalize("ＡＴＯＭＩＣ—structure") == "atomic structure"


@pytest.mark.parametrize(
    "topics",
    [
        [],
        [{"id": "a", "title": "A"}, {"id": "a", "title": "B"}],
        [{"id": "a", "title": "A", "prerequisites": ["missing"]}],
        [{"id": "a", "title": "A", "prerequisites": ["a"]}],
        [
            {"id": "a", "title": "A", "prerequisites": ["b"]},
            {"id": "b", "title": "B", "prerequisites": ["a"]},
        ],
        [{"id": "a", "title": "A", "weight": 0}],
        [{"id": "a", "title": "A", "weight": float("nan")}],
        [{"id": "a", "title": "   "}],
        [{"id": "a", "title": "A", "unknown": True}],
    ],
)
def test_invalid_schema(topics):
    with pytest.raises(ValidationError):
        Syllabus(topics=topics)


@pytest.mark.parametrize("material", ["", "   ", "x" * 200001])
def test_invalid_material(material):
    with pytest.raises(ValidationError):
        report("Photosynthesis", material)


def test_later_exact_wins_over_earlier_partial():
    result = report("atomic structure", "atomic theory. Atomic structure explains the atom")
    assert result.topics[0].status == "covered"
    assert result.topics[0].evidence.excerpt == "Atomic structure explains the atom"


def test_documented_negation_limitation():
    assert report("Photosynthesis", "We will not discuss photosynthesis").coverage_percent == 100


def test_benchmark_contract():
    cases = json.loads((Path(__file__).parents[1] / "benchmarks/cases.json").read_text("utf-8"))
    for case in cases:
        result = report(case["topic"], case["material"])
        assert result.topics[0].status == case["expected_status"], case["id"]


def test_topic_spanning_window_boundary():
    assert report("chemical bonding", "x " * 297 + "chemical bonding").coverage_percent == 100
