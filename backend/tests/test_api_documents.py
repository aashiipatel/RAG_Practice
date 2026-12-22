import io


def upload(client, filename, content: bytes):
    return client.post(
        "/documents/upload",
        files={"file": (filename, io.BytesIO(content), "text/plain")},
    )


def test_health_endpoint(api_client):
    r = api_client.get("/health")
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["llm_configured"] is True


def test_upload_and_list_document(api_client):
    r = upload(api_client, "notes.txt", b"Artificial intelligence is transforming many industries. " * 10)
    assert r.status_code == 200, r.text
    body = r.json()
    assert body["status"] == "indexed"
    assert body["chunk_count"] > 0

    listed = api_client.get("/documents").json()
    assert listed["total"] == 1
    assert listed["documents"][0]["filename"] == "notes.txt"


def test_duplicate_upload_rejected(api_client):
    content = b"Duplicate content test. " * 10
    first = upload(api_client, "dup.txt", content)
    assert first.status_code == 200
    second = upload(api_client, "dup.txt", content)
    assert second.status_code == 400
    assert "already uploaded" in second.json()["detail"]


def test_unsupported_file_type_rejected(api_client):
    r = upload(api_client, "malware.exe", b"binary content")
    assert r.status_code == 400
    assert "Unsupported file type" in r.json()["detail"]


def test_empty_file_rejected(api_client):
    r = upload(api_client, "empty.txt", b"")
    assert r.status_code == 400


def test_delete_document(api_client):
    uploaded = upload(api_client, "to_delete.txt", b"Content that will be deleted. " * 10).json()
    doc_id = uploaded["doc_id"]

    deleted = api_client.delete(f"/documents/{doc_id}")
    assert deleted.status_code == 200
    assert deleted.json()["deleted"] is True

    listed = api_client.get("/documents").json()
    assert listed["total"] == 0


def test_delete_nonexistent_document_returns_404(api_client):
    r = api_client.delete("/documents/does-not-exist")
    assert r.status_code == 404


def test_delete_does_not_affect_other_documents(api_client):
    doc1 = upload(api_client, "keep.txt", b"Keep this document content. " * 10).json()
    doc2 = upload(api_client, "remove.txt", b"Remove this document content. " * 10).json()

    api_client.delete(f"/documents/{doc2['doc_id']}")

    listed = api_client.get("/documents").json()
    assert listed["total"] == 1
    assert listed["documents"][0]["doc_id"] == doc1["doc_id"]


def test_stats_reflect_real_state(api_client):
    upload(api_client, "s1.txt", b"Stats content one. " * 10)
    upload(api_client, "s2.txt", b"Stats content two. " * 10)
    stats = api_client.get("/stats").json()
    assert stats["document_count"] == 2
    assert stats["total_chunks"] > 0
    assert stats["embedding_model"] == "all-MiniLM-L6-v2"
