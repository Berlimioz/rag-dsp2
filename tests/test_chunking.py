"""Tests for the corpus chunker.

Run: uv run pytest tests/test_chunking.py -q
"""

import pytest

from rag_dsp2.ingestion.chunking import chunk_unit
from rag_dsp2.ingestion.dsp2_corpus import CELEXES, corpus_path, parse_corpus

corpus_available = pytest.mark.skipif(
    not all(corpus_path(celex).exists() for celex in CELEXES),
    reason="corpus not downloaded; run scripts/fetch_corpus.py",
)


@corpus_available
def test_a_list_item_never_leaves_without_its_lead_in():
    """Item q) of article 5 is 55 characters of nothing on its own: read apart
    from the sentence that introduces the list, "the address of the
    applicant's head office" states no obligation and answers no question."""
    article = parse_corpus("32015L2366").by_reference("DSP2-art-5")

    display_corpus_unit(article)
    chunks = chunk_unit(article, max_chars=1000)
    for c in chunks:
        display_chunk(c)
    assert len(chunks) > 1, "9351 characters cannot fit in one 1000-char chunk"
    holding_q = [
        c for c in chunks if "q) l'adresse de l'administration centrale" in c.text
    ]
    assert len(holding_q) == 1, "item q) must land in exactly one chunk"
    assert "L'obtention de l'agrément" in holding_q[0].text


def display_corpus_unit(unit):
    print(f"--- CORPUS UNIT --- {unit.citation} --- ")
    print(unit.text)


def display_chunk(chunk):
    print(f"*** Chunk {chunk.reference} ***")
    print(chunk.text)
