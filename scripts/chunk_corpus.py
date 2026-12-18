from rag_dsp2.ingestion.chunking import chunk_unit
from rag_dsp2.ingestion.dsp2_corpus import CELEXES, parse_corpus
from rag_dsp2.schemas.corpus import ParsedAct


def summarise(act: ParsedAct, max_chars: int) -> None:
    units = act.units
    if not units:
        pass
    else:
        chunks = [c for unit in units for c in chunk_unit(unit, max_chars)]
        lengths = sorted(len(chunk.text) for chunk in chunks)
        total = sum(lengths)
        print(
            f"MAX CHARS : {max_chars:5} -> {len(chunks):4} chunks · {total:7} chars · "
            f"shortest {lengths[0]:5} · median {lengths[len(lengths) // 2]:5} · "
            f"p90 {lengths[int(len(lengths) * 0.9)]} · longest {lengths[-1]:5}"
        )


# For different MAX_CHARS, what is the result ?
for celex in CELEXES:
    print(
        f"\n--------------------------\n---- Celex {celex} ----\n--------------------------"
    )
    for max_chars in [200, 500, 1000, 2000, 3000, 4000, 5000]:
        act = parse_corpus(celex)
        summarise(act=act, max_chars=max_chars)
