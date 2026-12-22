import os
import tempfile

from src.data_loader import load_all_documents


def test_loads_txt_file():
    with tempfile.TemporaryDirectory() as d:
        path = os.path.join(d, "sample.txt")
        with open(path, "w") as f:
            f.write("Hello world, this is a test document.")
        docs = load_all_documents(d)
        assert len(docs) == 1
        assert "Hello world" in docs[0].page_content


def test_loads_multiple_formats_ignores_unsupported():
    with tempfile.TemporaryDirectory() as d:
        with open(os.path.join(d, "a.txt"), "w") as f:
            f.write("Document A content.")
        with open(os.path.join(d, "b.txt"), "w") as f:
            f.write("Document B content.")
        with open(os.path.join(d, "ignored.xyz"), "w") as f:
            f.write("not a supported type")
        docs = load_all_documents(d)
        assert len(docs) == 2


def test_empty_directory_returns_empty_list():
    with tempfile.TemporaryDirectory() as d:
        docs = load_all_documents(d)
        assert docs == []
