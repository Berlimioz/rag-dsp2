"""Parse the corpus and dump it, to read the parse before trusting it.

Usage:
    uv run python scripts/parse_corpus.py           # summary only
    uv run python scripts/parse_corpus.py --dump    # + data/parsed/<celex>.json

The summary is the part that matters: a unit count per kind, the longest and
shortest units, and the text of one article in full. A chunker is only as
good as what it is fed, so this is the last point where a bad parse is still
cheap to see.
"""

import json
import sys
from pathlib import Path

from rag_dsp2.ingestion.dsp2_corpus import CELEXES, PROJECT_ROOT, parse_corpus
from rag_dsp2.schemas.corpus import ParsedAct

PARSED_DIR = PROJECT_ROOT / "data" / "parsed"
SAMPLE = {"32015L2366": "DSP2-art-97", "32018R0389": "RTS-SCA-art-4"}


def summarise(act: ParsedAct) -> None:
    metadata = act.metadata
    print(f"\n=== {metadata.short_name} ({metadata.celex}) ===")
    print(f"{metadata.title}")
    print(f"{metadata.subject[:100]}...")
    print(f"adopted {metadata.adopted_on} · JO {metadata.oj_reference}")

    for kind in ("recital", "article", "annex"):
        units = act.of_kind(kind)
        if not units:
            continue
        lengths = sorted(len(unit.text) for unit in units)
        total = sum(lengths)
        print(
            f"  {kind:8} {len(units):4} units · {total:7} chars · "
            f"shortest {lengths[0]:5} · median {lengths[len(lengths) // 2]:5} · "
            f"longest {lengths[-1]:5}"
        )

    sample = act.by_reference(SAMPLE[metadata.celex])
    if sample:
        print(f"\n--- {sample.citation} ---")
        print(" > " + "\n > ".join(sample.breadcrumb))
        print(sample.text)


def dump(act: ParsedAct) -> Path:
    PARSED_DIR.mkdir(parents=True, exist_ok=True)
    destination = PARSED_DIR / f"{act.metadata.celex}.json"
    destination.write_text(
        json.dumps(act.model_dump(mode="json"), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return destination


if __name__ == "__main__":
    for celex in CELEXES:
        act = parse_corpus(celex)
        summarise(act)
        if "--dump" in sys.argv:
            print(f"\nwritten to {dump(act).relative_to(PROJECT_ROOT)}")
