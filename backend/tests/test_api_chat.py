import io


def upload(client, filename, content: bytes):
    return client.post(
        "/documents/upload",
        files={"file": (filename, io.BytesIO(content), "text/plain")},
    )


def test_chat_with_no_documents_returns_graceful_answer(api_client):
    r = api_client.post("/chat", json={"question": "What is in my documents?"})
    assert r.status_code == 200
    body = r.json()
    assert body["sources"] == []
    assert "don't have" in body["answer"].lower()


def test_chat_returns_grounded_answer_with_sources(api_client):
    upload(api_client, "facts.txt", b"The Eiffel Tower is located in Paris, France. " * 10)
    r = api_client.post("/chat", json={"question": "Where is the Eiffel Tower?"})
    assert r.status_code == 200
    body = r.json()
    assert body["answer"]
    assert len(body["sources"]) > 0
    assert body["sources"][0]["document"] == "facts.txt"


def test_chat_history_records_turns(api_client):
    upload(api_client, "h.txt", b"History test content. " * 10)
    api_client.post("/chat", json={"question": "First question?"})
    api_client.post("/chat", json={"question": "Second question?"})

    history = api_client.get("/chat/history").json()
    assert len(history["turns"]) == 2


def test_chat_history_can_be_cleared(api_client):
    upload(api_client, "h2.txt", b"More history content. " * 10)
    api_client.post("/chat", json={"question": "Q1"})
    api_client.delete("/chat/history")
    history = api_client.get("/chat/history").json()
    assert len(history["turns"]) == 0


def test_chat_rejects_empty_question(api_client):
    r = api_client.post("/chat", json={"question": ""})
    assert r.status_code == 422


def test_end_to_end_upload_to_cited_answer(api_client):
    """Full pipeline: upload -> index -> ask -> retrieve -> answer with source attribution."""
    upload_resp = upload(
        api_client, "report.txt",
        b"Quarterly revenue grew 12 percent driven by strong cloud demand. " * 10,
    )
    assert upload_resp.status_code == 200
    assert upload_resp.json()["status"] == "indexed"

    chat_resp = api_client.post("/chat", json={"question": "How much did revenue grow?"})
    assert chat_resp.status_code == 200
    body = chat_resp.json()
    assert body["answer"]
    assert any(s["document"] == "report.txt" for s in body["sources"])
