from fastapi.testclient import TestClient

from services.api.app.main import app

client = TestClient(app)


def test_health_check() -> None:
    response = client.get("/healthz")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_brief_preserves_source_text_and_orders_by_term_overlap() -> None:
    question = "What changed in climate policy this year?"
    first_excerpt = " A general note about changing public plans.\n"
    second_excerpt = "Climate policy changed after the new climate review."
    response = client.post(
        "/api/v1/briefs",
        json={
            "question": question,
            "sources": [
                {
                    "title": "General report",
                    "url": "https://example.org/general",
                    "excerpt": first_excerpt,
                },
                {
                    "title": "Climate report",
                    "url": "https://example.org/climate",
                    "excerpt": second_excerpt,
                },
            ],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["question"] == question
    assert body["evidence"][0]["source_id"] == "S2"
    assert body["evidence"][0]["excerpt"] == second_excerpt
    assert body["evidence"][0]["query_term_overlap"] == 3
    assert body["evidence"][1]["source_id"] == "S1"
    assert body["evidence"][1]["excerpt"] == first_excerpt
    assert body["evidence"][1]["query_term_overlap"] == 0
    assert len(body["id"]) == 36
    assert body["limitations"]


def test_brief_rejects_non_https_source_urls() -> None:
    response = client.post(
        "/api/v1/briefs",
        json={
            "question": "What does this source say?",
            "sources": [
                {
                    "title": "Insecure source",
                    "url": "http://example.org/report",
                    "excerpt": "A supplied excerpt.",
                }
            ],
        },
    )

    assert response.status_code == 422
    assert "HTTPS" in response.text


def test_brief_rejects_credentials_in_source_url() -> None:
    response = client.post(
        "/api/v1/briefs",
        json={
            "question": "What does this source say?",
            "sources": [
                {
                    "title": "Credentialed URL",
                    "url": "https://user:password@example.org/report",
                    "excerpt": "A supplied excerpt.",
                }
            ],
        },
    )

    assert response.status_code == 422
    assert "credentials" in response.text


def test_brief_rejects_invalid_port_in_source_url() -> None:
    response = client.post(
        "/api/v1/briefs",
        json={
            "question": "What does this source say?",
            "sources": [
                {
                    "title": "Invalid port",
                    "url": "https://example.org:70000/report",
                    "excerpt": "A supplied excerpt.",
                }
            ],
        },
    )

    assert response.status_code == 422
    assert "valid HTTPS URL" in response.text


def test_brief_rejects_blank_question() -> None:
    response = client.post(
        "/api/v1/briefs",
        json={
            "question": "        ",
            "sources": [
                {
                    "title": "Report",
                    "url": "https://example.org/report",
                    "excerpt": "A supplied excerpt.",
                }
            ],
        },
    )

    assert response.status_code == 422


def test_brief_rejects_more_than_twenty_sources() -> None:
    response = client.post(
        "/api/v1/briefs",
        json={
            "question": "What does this source say?",
            "sources": [
                {
                    "title": f"Report {index}",
                    "url": f"https://example.org/report-{index}",
                    "excerpt": "A supplied excerpt.",
                }
                for index in range(21)
            ],
        },
    )

    assert response.status_code == 422


def test_brief_rejects_combined_input_over_limit() -> None:
    response = client.post(
        "/api/v1/briefs",
        json={
            "question": "What does this source say?",
            "sources": [
                {
                    "title": f"Report {index}",
                    "url": f"https://example.org/report-{index}",
                    "excerpt": "x" * 16_000,
                }
                for index in range(7)
            ],
        },
    )

    assert response.status_code == 422
    assert "Combined question and source text" in response.text
