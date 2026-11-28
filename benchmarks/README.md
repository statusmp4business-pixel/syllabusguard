# Educational behavior benchmark v0.1

This Apache-2.0 dataset contains **24 original synthetic cases**, authored for
this project. No student data, scraped material, or textbook excerpts are
included. Entries use a topic, short material, language group and expected
engine status.

Run `python benchmarks/evaluate.py`. It reports passed/total cases per language
and fails with a nonzero exit code if a behavior expectation changes.

The dataset covers English, Malayalam, Hindi, cross-language aliases, absent
topics, partial/reordered tokens, punctuation, word boundaries and stopwords.
It also records **known limitations**: negated mentions still count as covered;
paraphrases and unlisted translations can be missing despite conceptual
relevance. Those expected statuses describe this engine, not human judgments
of educational completeness.

This is a development regression benchmark, not an independent evaluation set.
It is small, manually constructed, glossary-aligned, and not representative of
real curricula. Passing all cases must not be advertised as 100% educational
accuracy. No educational validation or native-speaker review is claimed.

Future evaluation should use consenting educators, independently labeled notes,
explicit licenses, separate development/held-out splits, and per-language
precision/recall with documented annotation disagreements.
