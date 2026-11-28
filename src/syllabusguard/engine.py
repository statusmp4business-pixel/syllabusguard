"""Deterministic lexical evidence; scores are not probabilities."""

import json
import re
import unicodedata
from functools import lru_cache
from importlib.resources import files

from .models import AnalysisRequest, Evidence, Reference, Report, Topic, TopicResult

STOPWORDS = {"a", "an", "the", "of", "and", "in", "to", "for", "के", "का", "की"}
LIMITATIONS = [
    "Coverage indicates a phrase mention, not factual accuracy, depth, or student mastery.",
    "Partial matches use token overlap; negation, context, and paraphrases are not understood.",
    "Cross-language matching is limited to the bundled concept glossary and supplied aliases.",
    "References are catalog suggestions, not citation verification or fact checking.",
]


def normalize(text: str) -> str:
    """Preserve Unicode letters, numbers and marks, including Indic vowel signs."""
    value = unicodedata.normalize("NFKC", text).casefold()
    return " ".join(
        "".join(char if unicodedata.category(char)[0] in "LNM" else " " for char in value).split()
    )


@lru_cache(maxsize=1)
def concepts() -> dict[str, list[str]]:
    return json.loads(files("syllabusguard").joinpath("data/concepts.json").read_text("utf-8"))


@lru_cache(maxsize=1)
def catalog() -> tuple[Reference, ...]:
    data = json.loads(files("syllabusguard").joinpath("data/references.json").read_text("utf-8"))
    return tuple(Reference.model_validate(item) for item in data)


def aliases_for(topic: Topic) -> list[str]:
    aliases = {normalize(text) for text in [topic.title, *topic.aliases]}
    for values in concepts().values():
        normalized = {normalize(value) for value in values}
        if aliases & normalized:
            aliases |= normalized
    return sorted(aliases - {""})


def reference_matches(aliases: list[str]) -> list[Reference]:
    return [
        ref.model_copy(deep=True)
        for ref in catalog()
        if any(normalize(topic) in aliases for topic in ref.topics)
    ]


def analyze(request: AnalysisRequest) -> Report:
    chunks = [
        piece[i : i + 600]
        for piece in re.split(r"[\n.!?।]+", request.material)
        for i in range(0, len(piece), 400)
        if piece[i : i + 600].strip()
    ]
    windows = [(chunk.strip(), normalize(chunk)) for chunk in chunks]
    results = []
    for topic in request.syllabus.topics:
        aliases = aliases_for(topic)
        best_score, best_evidence, covered = 0.0, None, False
        token_sets = [(alias, set(alias.split()) - STOPWORDS) for alias in aliases]
        for original, normalized in windows:
            padded = f" {normalized} "
            present = set(normalized.split())
            for alias, tokens in token_sets:
                exact = f" {alias} " in padded
                score = 1.0 if exact else (len(tokens & present) / len(tokens) if tokens else 0.0)
                if exact or score > best_score:
                    best_score = score
                    best_evidence = Evidence(
                        excerpt=original,
                        matched_alias=alias if exact else None,
                        token_overlap=round(score, 3),
                    )
                if exact:
                    covered = True
                    break
            if covered:
                break
        status = "covered" if covered else "partial" if best_score >= 0.5 else "missing"
        results.append(
            TopicResult(
                id=topic.id,
                title=topic.title,
                status=status,
                evidence=best_evidence if status != "missing" else None,
                references=reference_matches(aliases),
                unmet_prerequisites=[],
            )
        )
    statuses = {result.id: result.status for result in results}
    for topic, result in zip(request.syllabus.topics, results, strict=True):
        result.unmet_prerequisites = [
            key for key in topic.prerequisites if statuses[key] != "covered"
        ]
    total = sum(topic.weight for topic in request.syllabus.topics)
    covered_weight = sum(
        topic.weight
        for topic, result in zip(request.syllabus.topics, results, strict=True)
        if result.status == "covered"
    )
    return Report(
        syllabus_title=request.syllabus.title,
        coverage_percent=round(100 * covered_weight / total, 2),
        topics=results,
        missing_topics=[result.id for result in results if result.status == "missing"],
        knowledge_gaps=[
            result.id
            for result in results
            if result.status != "covered" or result.unmet_prerequisites
        ],
        limitations=LIMITATIONS,
    )
