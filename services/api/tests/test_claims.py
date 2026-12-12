from fastapi.testclient import TestClient

from services.api.app.claims import split_sentences
from services.api.app.main import app

client = TestClient(app)

SOURCES = [
    {
        "title": "Synthetic market report",
        "url": "https://example.org/report",
        "excerpt": "The synthetic widget market grew 12% in 2025. Adoption was strongest among mid-sized retailers.",
    },
    {
        "title": "Synthetic survey",
        "url": "https://example.org/survey",
        "excerpt": "Survey respondents cited cost as the main barrier to adoption.",
    },
]


def check(*claims: str) -> list[dict]:
    response = client.post("/api/v1/claim-checks", json={"claims": list(claims), "sources": SOURCES})
    assert response.status_code == 200, response.text
    return response.json()["checks"]


def test_supported_claim_quotes_exact_sentence() -> None:
    result = check("The synthetic widget market grew 12% in 2025.")[0]
    assert result["status"] == "supported"
    assert result["best_match"]["source_id"] == "S1"
    assert result["best_match"]["sentence"] == "The synthetic widget market grew 12% in 2025."


def test_number_mismatch_is_a_conflict() -> None:
    result = check("The synthetic widget market grew 20% in 2025.")[0]
    assert result["status"] == "conflict"
    assert "12" in result["explanation"]


def test_partial_and_not_found() -> None:
    partial, missing = check(
        "Cost was the main barrier according to survey respondents and regulators.",
        "Quantum batteries reduce shipping emissions.",
    )
    assert partial["status"] in {"partial", "supported"}
    assert partial["best_match"]["source_id"] == "S2"
    assert missing["status"] == "not_found"


def test_sentence_split_keeps_decimals() -> None:
    assert split_sentences("Growth was 3.5% overall. Margins fell.") == ["Growth was 3.5% overall.", "Margins fell."]


def test_validation() -> None:
    assert client.post("/api/v1/claim-checks", json={"claims": [], "sources": SOURCES}).status_code == 422
    assert client.post("/api/v1/claim-checks", json={"claims": ["short"], "sources": SOURCES}).status_code == 422
    bad = [{**SOURCES[0], "url": "http://example.org"}]
    assert client.post("/api/v1/claim-checks", json={"claims": ["A claim of length"], "sources": bad}).status_code == 422
