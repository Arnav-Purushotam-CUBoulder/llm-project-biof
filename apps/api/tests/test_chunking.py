from biof_connectors.chunking import chunk_text


def test_chunk_text_produces_overlapping_chunks() -> None:
    text = " ".join(["biology"] * 300)
    chunks = chunk_text(text, chunk_size=120, overlap=20)

    assert len(chunks) > 1
    assert all(chunk.token_count > 0 for chunk in chunks)
    assert all(len(chunk.embedding) == 8 for chunk in chunks)
