# Retrieval baseline — 19/12/2026

Measured on `84b2412`, `voyage-4` (1024 dim), cosine distance, `limit=5`, 336 chunks.
Three questions only: this is a smoke test, not a sample. The 30-question set of
step 7 is what will settle anything.

## A. Vector retrieval, whole corpus

`recall@5` **3/3** · `recall@1` **0/3** — the expected article came back at rank 2
every single time.

| | rank of expected | rank 1 returned | margin r1→r2 |
|---|---|---|---|
| q01 contactless | 2 | `RTS-SCA-rct-12#0` *(recital)* | 0.0178 |
| q02 AISP refresh | 2 | `RTS-SCA-art-36#1` *(correct)* | 0.0165 |
| q03 stolen card | 2 | `DSP2-rct-71#0` *(recital)* | 0.0073 |

Cause, counted in SQL: **144 of the 336 chunks are recitals (43%)** — 114 DSP2,
30 RTS, against 184 articles and 8 annexes. A recital is written as purpose and
intent ("il convient de trouver un juste équilibre…", "devrait"), which reads
closer to a natural-language question than an enacting article, which states.
The embedding is not wrong; it matches register. And a recital carries **no
normative value**: `DSP2-rct-71#0` does contain "50 EUR", yet citing recital 71
instead of article 74 is a mistake on regulatory text.

## B. Same questions, recitals filtered out

`recall@5` **3/3** · `recall@1` **3/3**.

| | rank of expected | margin r1→r2 | vs A |
|---|---|---|---|
| q01 contactless | **1** | 0.0270 | ×1.5 |
| q02 AISP refresh | **1** | 0.0165 | **unchanged** |
| q03 stolen card | **1** | 0.0705 | **×9.7** |

Two things worth keeping:

1. **q02's margin is unchanged to the digit.** Its top two were already articles,
   so the filter only removed noise below them. That is the diagnosis confirming
   itself: the gain comes from recitals specifically, nowhere else.
2. **Removing structural noise exposed the real difficulty.** q01's new rank 2 is
   its decoy, `RTS-SCA-art-16#0` — contactless versus remote low-value, two
   neighbouring exemptions, 0.027 apart. That is a genuine semantic confusion,
   and it was hidden behind the recitals.

## C. Numbers to carry forward

- **Distance scale**: a chunk retrieving itself sits at 0.14 when re-encoded as a
  query (0.0 as a document — that gap *is* the `input_type` asymmetry). Real
  questions sit at **0.35–0.55**. No absolute threshold is usable; the ranking
  carries the information, not the value.
- **Margins are the "before" of step 4** (hybrid BM25 + RRF). The articles hold the
  distinctive terms a lexical pass would see: "sans contact", "point de vente",
  "50 EUR". Caveat: RRF fuses **ranks**, not distances — the margin is the
  argument for adding a second signal, not the lever itself.
- **Index**: `EXPLAIN` shows `Index Scan using ix_chunks_embedding_hnsw` only when
  `enable_seqscan` is forced off. At 336 rows the planner picks a sequential scan
  and is right to (cost 145 against 1350). What the forced plan proves is that the
  index is *usable* — that `<=>` matches `vector_cosine_ops` — not that it is used.

## D. Decided, and still open

- **Decided**: recitals leave the citable set. Measured, not assumed.
- **Open, for step 6**: bring recitals back as *context* that may inform an answer
  but may never be cited as the rule. That is the legally correct model and it
  needs the prompt to carry two kinds of source, not one.

---

# Retrieval on the full evaluation set — 29/12/2026

Measured by `scripts/score_retrieval.py` on the 30-question set of `b2ef42e`,
`voyage-4` (1024 dim), cosine distance, `limit=5`, 336 chunks, recitals filtered.
Questions embedded as `input_type="query"` in a single request.

**Known-answer gate**: q01–q03 reproduce section B of 19/12 exactly — recall@1
3/3, margins equal to the third decimal. The scorer measures the same system.

## A. Aggregates

**recall@1 = 23/30 · recall@5 = 28/30.**

Reading correction: recall@1 is structurally capped at 27/30 — the three
`expected_mode: "all"` questions (q04, q29, q30) need two passages and can never
fit a top-1. On the 27 reachable questions: **23/27 (85%)**. And q30's "miss" is
in fact an optimal result: both expected passages sit at ranks 1 and 2.

## B. The seven non-hits, and what they group into

| | rank | margin r1→r2 | what happened |
|---|---|---|---|
| q16 refund deadline | 2 | 0.006 | decoy `DSP2-art-77#0` **wins rank 1** (the planned deadline lure) |
| q21 wrong IBAN | 3 | 0.014 | decoy `DSP2-art-89#0` **wins rank 1** (the planned near-miss) |
| q24 PISP credentials | 2 | 0.018 | expected at rank 2 |
| q26 SCA three factors | 4 | 0.020 | decoy `RTS-SCA-art-9#0` ahead — an "easy" question at rank 4 |
| q30 trusted beneficiary | 2 | 0.015 | both expected at ranks 1–2: optimal, capped by construction |
| q04 initial capital | — | 0.105 | **annexe I absent from top-5** (hit@5 fails) |
| q29 TRA exemption | — | 0.013 | **RTS annex table absent from top-5** (hit@5 fails) |

Two distinct diseases:

1. **Small-margin losses (q16, q21, q24, q26): every margin is ≤ 0.02.** The
   right passage is immediately behind a register-identical neighbour — the
   designed decoys win exactly where they were built to. This is the quadrant
   a second signal can flip: these four are **the named targets of step 4**
   (hybrid BM25 + RRF).
2. **Annex chunks do not surface (q04, q29).** Lists and bare tables are as far
   from a natural-language question as recital prose was close to one — the
   19/12 finding, inverted. Prognosis differs per case: q04 should fall to a
   lexical pass (annexe I literally contains "transmissions de fonds", the
   question's own words); q29 likely will not (the annex says "500 EUR", the
   question says "400 euros", zero shared vocabulary) — that one points to a
   structural article→annex link, not to BM25. To be measured, not assumed.

## C. Still pending

- The rank-1 distances of the three `out_of_corpus` questions are not logged in
  the scorer output yet (contract point 4).
- Decision to make next: generation eval (LLM-as-judge, faithfulness, the o02
  attribution lever) versus step 4 now that its targets are named.
