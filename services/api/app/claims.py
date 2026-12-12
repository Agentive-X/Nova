"""Deterministic claim checking against user-supplied source excerpts.

Each claim is compared with every source sentence by content-term overlap.
Numbers in the claim must appear in the best-matching sentence, otherwise the
claim is reported as a conflict. Quotes are exact source text.
"""

import re
from dataclasses import dataclass
from typing import Literal

STOPWORDS = frozenset(
    "a an the and or but of to in on at for by with from as is are was were be been being it its this that "
    "these those there their they them than then so such not no can could will would should may might has "
    "have had do does did into over under about after before more most less least very also which who whom "
    "what when where why how all any each per".split()
)
SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9\"'(])")
NUMBER = re.compile(r"\d+(?:[.,]\d+)*")
TERM = re.compile(r"[a-z0-9]+(?:[.,][0-9]+)*")

SUPPORTED_RATIO = 0.6
PARTIAL_RATIO = 0.3

Status = Literal["supported", "partial", "conflict", "not_found"]


@dataclass(frozen=True)
class SourceText:
    source_id: str
    title: str
    url: str
    excerpt: str


@dataclass(frozen=True)
class SentenceMatch:
    source_id: str
    source_title: str
    source_url: str
    sentence: str
    term_coverage: float


@dataclass(frozen=True)
class ClaimResult:
    claim: str
    status: Status
    explanation: str
    best_match: SentenceMatch | None


def _terms(text: str) -> set[str]:
    return {t for t in TERM.findall(text.casefold()) if t not in STOPWORDS and not NUMBER.fullmatch(t)}


def _numbers(text: str) -> set[str]:
    return {n.replace(",", "") for n in NUMBER.findall(text)}


def split_sentences(text: str) -> list[str]:
    return [s.strip() for s in SENTENCE_SPLIT.split(text.strip()) if s.strip()]


def check_claim(claim: str, sources: list[SourceText]) -> ClaimResult:
    claim_terms = _terms(claim)
    claim_numbers = _numbers(claim)
    best: SentenceMatch | None = None
    if claim_terms:
        for source in sources:
            for sentence in split_sentences(source.excerpt):
                coverage = len(claim_terms & _terms(sentence)) / len(claim_terms)
                if best is None or coverage > best.term_coverage:
                    best = SentenceMatch(source.source_id, source.title, source.url, sentence, round(coverage, 2))

    if best is None or best.term_coverage < PARTIAL_RATIO:
        return ClaimResult(claim, "not_found", "No source sentence shares enough key terms with this claim.", best)

    sentence_numbers = _numbers(best.sentence)
    missing = claim_numbers - sentence_numbers
    differing = sentence_numbers - claim_numbers
    if missing and differing:
        return ClaimResult(
            claim,
            "conflict",
            f"The closest source sentence gives {', '.join(sorted(differing))}, not {', '.join(sorted(missing))}.",
            best,
        )
    if missing:
        return ClaimResult(claim, "partial", f"The closest source sentence does not state {', '.join(sorted(missing))}.", best)
    if best.term_coverage >= SUPPORTED_RATIO:
        return ClaimResult(claim, "supported", "A source sentence contains most of the claim's key terms and numbers.", best)
    return ClaimResult(claim, "partial", "A source sentence covers only some of the claim's key terms.", best)
