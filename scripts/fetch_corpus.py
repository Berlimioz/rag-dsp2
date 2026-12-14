"""Download the two acts of the DSP2 corpus.

Usage:
    uv run python scripts/fetch_corpus.py

Both files land in `data/corpus/`, which is gitignored: the corpus is public
and re-downloadable, so it does not belong in the repository.
"""

from rag_dsp2.ingestion.dsp2_corpus import CELEXES, download_corpus

if __name__ == "__main__":
    for celex in CELEXES:
        download_corpus(celex)
