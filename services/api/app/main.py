import re
from datetime import UTC, datetime
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from .claims import SourceText, check_claim

MAX_SOURCES = 20
MAX_REQUEST_CHARACTERS = 100_000
LIMITATIONS = [
    "Sources and excerpts were supplied by the user; Nova did not fetch or verify them.",
    "Evidence is ordered by simple query-term overlap, not by assessed relevance or confidence.",
    "Nova does not synthesize conclusions or independently validate source claims.",
]


class SourceInput(BaseModel):
    model_config = ConfigDict(extra="forbid")

    title: str = Field(min_length=1, max_length=200)
    url: str = Field(min_length=1, max_length=2048)
    excerpt: str = Field(min_length=1, max_length=16_000)

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Source title must not be blank.")
        return value

    @field_validator("url")
    @classmethod
    def url_must_be_https(cls, value: str) -> str:
        try:
            parsed = urlsplit(value)
            hostname = parsed.hostname
            port = parsed.port
        except ValueError as error:
            raise ValueError("Source URL must be a valid HTTPS URL.") from error

        if (
            parsed.scheme.lower() != "https"
            or not parsed.netloc
            or not hostname
            or any(character.isspace() for character in value)
            or (port is not None and not 1 <= port <= 65535)
            or parsed.username is not None
            or parsed.password is not None
        ):
            raise ValueError(
                "Source URL must use HTTPS and must not contain credentials."
            )
        return value


class BriefRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    question: str = Field(min_length=8, max_length=500)
    sources: list[SourceInput] = Field(min_length=1, max_length=MAX_SOURCES)

    @field_validator("question")
    @classmethod
    def question_must_not_be_blank(cls, value: str) -> str:
        if len(value.strip()) < 8:
            raise ValueError(
                "Question must contain at least 8 non-whitespace characters."
            )
        return value.strip()

    @model_validator(mode="after")
    def request_must_be_bounded(self) -> "BriefRequest":
        total_characters = len(self.question) + sum(
            len(source.title) + len(source.url) + len(source.excerpt)
            for source in self.sources
        )
        if total_characters > MAX_REQUEST_CHARACTERS:
            raise ValueError(
                f"Combined question and source text must not exceed "
                f"{MAX_REQUEST_CHARACTERS} characters."
            )
        return self


class EvidenceItem(BaseModel):
    source_id: str
    source_title: str
    source_url: str
    excerpt: str
    query_term_overlap: int


class BriefResponse(BaseModel):
    id: str
    question: str
    generated_at: datetime
    evidence: list[EvidenceItem]
    limitations: list[str]


app = FastAPI(
    title="Nova Research API",
    version="0.2.0",
    description="Local-only API for ordering user-provided research excerpts and checking claims against them.",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://127.0.0.1:5173",
        "http://localhost:5173",
    ],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)


def query_term_overlap(question: str, excerpt: str) -> int:
    question_terms = set(re.findall(r"\w+", question.casefold()))
    excerpt_terms = set(re.findall(r"\w+", excerpt.casefold()))
    return len(question_terms & excerpt_terms)


@app.get("/healthz")
def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/v1/briefs", response_model=BriefResponse)
def create_brief(request: BriefRequest) -> BriefResponse:
    evidence = [
        EvidenceItem(
            source_id=f"S{index}",
            source_title=source.title,
            source_url=source.url,
            excerpt=source.excerpt,
            query_term_overlap=query_term_overlap(request.question, source.excerpt),
        )
        for index, source in enumerate(request.sources, start=1)
    ]
    evidence.sort(key=lambda item: -item.query_term_overlap)

    return BriefResponse(
        id=str(uuid4()),
        question=request.question,
        generated_at=datetime.now(UTC),
        evidence=evidence,
        limitations=LIMITATIONS,
    )


CLAIM_CHECK_LIMITATIONS = [
    "Claims were compared only with the excerpts supplied; Nova did not fetch or verify the sources.",
    "Matching uses shared key terms and exact numbers, not meaning. 'Supported' means a sentence states similar words, not that the claim is true.",
    "Paraphrased support can appear as 'partial' or 'not found'; read the quoted sentence before relying on a status.",
]


class ClaimCheckRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    claims: list[str] = Field(min_length=1, max_length=20)
    sources: list[SourceInput] = Field(min_length=1, max_length=MAX_SOURCES)

    @field_validator("claims")
    @classmethod
    def claims_must_be_bounded(cls, value: list[str]) -> list[str]:
        cleaned = [claim.strip() for claim in value]
        if any(not 8 <= len(claim) <= 500 for claim in cleaned):
            raise ValueError("Each claim must be 8 to 500 characters.")
        return cleaned

    @model_validator(mode="after")
    def request_must_be_bounded(self) -> "ClaimCheckRequest":
        total = sum(map(len, self.claims)) + sum(len(s.title) + len(s.url) + len(s.excerpt) for s in self.sources)
        if total > MAX_REQUEST_CHARACTERS:
            raise ValueError(f"Combined claims and source text must not exceed {MAX_REQUEST_CHARACTERS} characters.")
        return self


class ClaimEvidence(BaseModel):
    source_id: str
    source_title: str
    source_url: str
    sentence: str
    term_coverage: float


class ClaimCheck(BaseModel):
    claim: str
    status: str
    explanation: str
    best_match: ClaimEvidence | None


class ClaimCheckResponse(BaseModel):
    id: str
    generated_at: datetime
    checks: list[ClaimCheck]
    limitations: list[str]


@app.post("/api/v1/claim-checks", response_model=ClaimCheckResponse)
def create_claim_checks(request: ClaimCheckRequest) -> ClaimCheckResponse:
    sources = [
        SourceText(f"S{index}", source.title, source.url, source.excerpt)
        for index, source in enumerate(request.sources, start=1)
    ]
    checks = []
    for claim in request.claims:
        result = check_claim(claim, sources)
        match = result.best_match
        checks.append(
            ClaimCheck(
                claim=result.claim,
                status=result.status,
                explanation=result.explanation,
                best_match=ClaimEvidence(**match.__dict__) if match else None,
            )
        )
    return ClaimCheckResponse(
        id=str(uuid4()), generated_at=datetime.now(UTC), checks=checks, limitations=CLAIM_CHECK_LIMITATIONS
    )
