import re
from datetime import UTC, datetime
from urllib.parse import urlsplit
from uuid import uuid4

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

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
    version="0.1.0",
    description="Local-only API for ordering user-provided research excerpts.",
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
