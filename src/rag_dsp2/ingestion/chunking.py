"""Cut parsed corpus units into chunks fit for embedding.

A unit that fits the budget becomes one chunk, untouched. A longer one is cut
on the block boundaries the parser already produced — `CorpusUnit.text` holds
one block per line — and every chunk carries the lines that *introduce* its
list items. Without them, "q) the address of the applicant's head office"
states no obligation and answers no question: it is the sentence above the
list that says an authorisation is being applied for.

Only `rank()` knows anything about the Official Journal's conventions. The
cutting itself is plain text handling, so porting this to another corpus means
rewriting one function.
"""

import re

from pydantic import BaseModel

from rag_dsp2.schemas.corpus import CorpusUnit

# Budget per chunk. Characters, not tokens: the tokenizer depends on the
# embedding model, which is not picked yet. ~3.5 to 4 characters per token in
# French, so 3000 is roughly 800 tokens.
MAX_CHARS = 3000

# "a) ", "q) ", "1) " — an item hanging off the line above it.
# Note what is NOT here: "1." and "2.". A numbered *paragraph* ends in a dot and
# is autonomous; a numbered *list item* ends in a parenthesis and is not. The
# whole lead-in rule rests on that one character.
ITEM = re.compile(r"^([a-z]{1,2}|\d{1,2})\)\s")

# "i) ", "ii) " — a sub-item, hanging off an item which itself hangs off a
# paragraph.
SUB_ITEM = re.compile(r"^[ivx]{1,4}\)\s")


class Chunk(BaseModel):
    """One embeddable, citable piece of a unit."""

    reference: str  # "DSP2-art-5#2" — the unit's reference plus an ordinal
    index: int  # position among the unit's chunks, in reading order
    citation: str  # the unit's citation line, copied for display
    text: str  # the legal text, lead-ins restored


def rank(line: str) -> int:
    """How deep in the list hierarchy this block sits.

    0 — a paragraph or plain text: it introduces, it is never introduced.
    1 — a list item: needs the rank-0 line above it.
    2 — a sub-item: needs both levels above it.

    The indentation settles the `i)` ambiguity. Flush left, `i)` is the ninth
    letter of an a)-to-q) list (two cases in the corpus: DSP2 articles 3 and
    5); indented, it is the first roman numeral of a sub-list (37 cases).
    """
    stripped = line.strip()
    if line.startswith(" ") and SUB_ITEM.match(stripped):
        return 2
    if ITEM.match(stripped):
        return 1
    return 0


def lead_ins(lines: list[str]) -> list[list[str]]:
    """For each line, the chain of lines introducing it, outermost first.

    A line at rank *r* is introduced by the nearest preceding line of every
    rank below *r*. A new line at rank *r* ends the scope of anything deeper:
    once a fresh paragraph opens, the items of the previous list are done.
    """
    chains: list[list[str]] = []
    innermost: dict[int, str] = {}
    for line in lines:
        level = rank(line)
        chains.append([innermost[above] for above in sorted(innermost) if above < level])
        innermost = {above: text for above, text in innermost.items() if above < level}
        innermost[level] = line
    return chains


def _assemble(lines: list[str], chains: list[list[str]], group: list[int]) -> str:
    """Render a group of line indices, restoring the lead-ins it lacks."""
    rendered: list[str] = []
    for position in group:
        for lead in chains[position]:
            if lead not in rendered:
                rendered.append(lead)
        rendered.append(lines[position])
    return "\n".join(rendered)


def chunk_unit(unit: CorpusUnit, max_chars: int = MAX_CHARS) -> list[Chunk]:
    """Cut one unit into chunks of at most `max_chars`, lead-ins included.

    The budget is measured on the *assembled* chunk: a lead-in repeated in
    front of its items counts against it, which is why a group holding a long
    lead-in holds fewer items.

    One case escapes the budget: a single block longer than `max_chars` with
    its lead-ins. It is emitted whole rather than cut mid-sentence. The corpus
    has a few (the longest block is 2495 characters, DSP2 recital 68), so a
    budget above that keeps the case theoretical. Cutting inside a block is
    deliberately left out for now.
    """
    if len(unit.text) <= max_chars:
        return [
            Chunk(
                reference=f"{unit.reference}#0",
                index=0,
                citation=unit.citation,
                text=unit.text,
            )
        ]

    lines = unit.text.split("\n")
    chains = lead_ins(lines)

    groups: list[list[int]] = []
    current: list[int] = []
    for position in range(len(lines)):
        if current and len(_assemble(lines, chains, [*current, position])) > max_chars:
            groups.append(current)
            current = []
        current.append(position)
    if current:
        groups.append(current)

    return [
        Chunk(
            reference=f"{unit.reference}#{index}",
            index=index,
            citation=unit.citation,
            text=_assemble(lines, chains, group),
        )
        for index, group in enumerate(groups)
    ]
