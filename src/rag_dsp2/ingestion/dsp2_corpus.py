"""Download and parse the DSP2 corpus from EUR-Lex.

The corpus is two acts: the directive (CELEX 32015L2366) and the delegated
regulation on strong customer authentication (32018R0389). EUR-Lex serves them
as XHTML whose `id` attributes mirror the legal structure, which is what makes
a structure-aware parse possible at all:

    div.eli-container                       the act
      div#tit_1.eli-main-title              its title block
      div#pbl_1                             the preamble
        div#rct_1 ... div#rct_113           the recitals
      div#enc_1                             the enacting terms
        div#tis_II                          TITRE II
          div#tis_II.cpt_1                  CHAPITRE 1
            div#tis_II.cpt_1.sct_1           Section 1
              div#art_5                       Article 5
      div#fnp_1                             the footnotes (dropped)
    div#anx_I, div#anx_II                   the annexes

Note the ids: a division is dotted and cumulative (`tis_II.cpt_1.sct_1`), an
article is always flat (`art_5`), which is why the article number is read off
the id rather than off the heading — the heading says "Article premier".
"""

import re
import urllib.request
from datetime import date
from pathlib import Path

from bs4 import BeautifulSoup, Tag

from rag_dsp2.ingestion.xhtml_text import (
    child_with_class,
    class_filter,
    inline_text,
    render_element,
    to_text,
)
from rag_dsp2.schemas.corpus import (
    KIND_CODES,
    SHORT_NAMES,
    ActMetadata,
    CorpusUnit,
    ParsedAct,
    UnitKind,
)

PROJECT_ROOT = Path(__file__).resolve().parents[3]
# The source is XML, not HTML. Consequence to keep in mind: in XML mode bs4
# keeps `class` as a plain string, so class tests go through
# `xhtml_text.has_class` / `class_filter`, never through bs4's own matching.
XHTML_PARSER = "lxml-xml"
CORPUS_DIR = PROJECT_ROOT / "data" / "corpus"
CELEXES = tuple(SHORT_NAMES)

# Divisions that nest articles. Their id is dotted; only the last segment
# names the division itself.
DIVISION_PREFIXES = ("tis_", "cpt_", "sct_")

ARTICLE_ID = re.compile(r"^art_(\d+)$")
RECITAL_ID = re.compile(r"^rct_(\d+)$")
ANNEX_ID = re.compile(r"^anx_(\w+)$")

FRENCH_MONTHS = {
    "janvier": 1,
    "février": 2,
    "mars": 3,
    "avril": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "août": 8,
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "décembre": 12,
}
ADOPTION_DATE = re.compile(r"^du (\d{1,2})(?:er)? (\S+) (\d{4})$", re.IGNORECASE)
PUBLICATION_DATE = re.compile(r"^(\d{1,2})\.(\d{1,2})\.(\d{4})$")


# ----- Fetching -----


def corpus_path(celex: str) -> Path:
    return CORPUS_DIR / f"{celex}.xhtml"


def download_corpus(celex: str) -> Path:
    """Fetch one act from the EUR-Lex content negotiation endpoint.

    Downloads to a temporary name and renames only once the body is written:
    an interrupted download must not leave a truncated file that later looks
    like a valid cache hit.
    """
    destination = corpus_path(celex)
    if destination.exists():
        print(f"{destination.name} already there, not downloading it again.")
        return destination

    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(f"temp_{celex}.xhtml")
    request = urllib.request.Request(
        f"http://publications.europa.eu/resource/celex/{celex}",
        headers={"Accept": "application/xhtml+xml", "Accept-Language": "fra"},
    )
    with urllib.request.urlopen(request, timeout=60) as response:
        partial.write_bytes(response.read())
    partial.rename(destination)
    print(f"{destination.name} downloaded.")
    return destination


def parse_xhtml(raw: str) -> BeautifulSoup:
    return BeautifulSoup(raw, XHTML_PARSER)


def load_corpus(celex: str) -> BeautifulSoup:
    path = corpus_path(celex)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} is missing. Run `uv run python scripts/fetch_corpus.py` first."
        )
    return parse_xhtml(path.read_text(encoding="utf-8"))


def get_corpus(celex: str) -> BeautifulSoup:
    download_corpus(celex)
    return load_corpus(celex)


# ----- Metadata -----


def _parse_adoption_date(line: str) -> date | None:
    match = ADOPTION_DATE.match(line)
    if not match:
        return None
    day, month_name, year = match.groups()
    month = FRENCH_MONTHS.get(month_name.lower())
    return date(int(year), month, int(day)) if month else None


def _parse_publication_date(line: str) -> date | None:
    match = PUBLICATION_DATE.match(line)
    if not match:
        return None
    day, month, year = (int(part) for part in match.groups())
    return date(year, month, day)


def parse_metadata(soup: BeautifulSoup, celex: str) -> ActMetadata:
    """Read the act's identity off its title block and page header.

    The title block is a flat list of paragraphs with no markup to tell them
    apart, so each line is identified by what it looks like: the first one is
    the act's name, one matches a date, one is the EEA-relevance boilerplate,
    and what remains is the subject.
    """
    title_block = soup.find("div", class_=class_filter("eli-main-title"))
    lines = [inline_text(p) for p in title_block.find_all("p")]
    lines = [line for line in lines if line]

    adopted_on = next(
        filter(None, (_parse_adoption_date(line) for line in lines)), None
    )
    subject_lines = [
        line
        for line in lines[1:]
        if not ADOPTION_DATE.match(line) and not line.startswith("(Texte présentant")
    ]

    header = soup.find("p", class_=class_filter("oj-hd-date"))
    reference = soup.find("p", class_=class_filter("oj-hd-oj"))
    return ActMetadata(
        celex=celex,
        short_name=SHORT_NAMES.get(celex, celex),
        title=lines[0],
        subject=" ".join(subject_lines),
        adopted_on=adopted_on,
        published_on=_parse_publication_date(inline_text(header)) if header else None,
        oj_reference=inline_text(reference) if reference else None,
    )


# ----- Units -----


def _body_text(node: Tag, *skip: Tag | None) -> str:
    """Render a unit's body, minus the elements the caller already read as its
    label and heading — compared by identity, so a heading that repeats a
    class used elsewhere in the same unit is not dropped twice."""
    blocks: list[str] = []
    for child in node.find_all(recursive=False):
        if any(child is skipped for skipped in skip):
            continue
        blocks.extend(render_element(child))
    return to_text(blocks)


def _build_unit(
    metadata: ActMetadata,
    kind: UnitKind,
    number: str,
    label: str,
    heading: str | None,
    breadcrumb: list[str],
    text: str,
) -> CorpusUnit:
    return CorpusUnit(
        celex=metadata.celex,
        short_name=metadata.short_name,
        reference=f"{metadata.short_name}-{KIND_CODES[kind]}-{number}",
        kind=kind,
        number=number,
        label=label,
        heading=heading,
        breadcrumb=breadcrumb,
        text=text,
    )


def parse_recitals(soup: BeautifulSoup, metadata: ActMetadata) -> list[CorpusUnit]:
    """The numbered recitals of the preamble.

    They are the act's stated intent — worth retrieving, but never mistaken
    for an article, hence their own `kind`.
    """
    preamble = soup.find("div", id="pbl_1")
    units = []
    for div in preamble.find_all("div", id=RECITAL_ID):
        number = RECITAL_ID.match(div["id"]).group(1)
        # The recital number is the marker of its single-row layout table, so
        # the rendered body already starts with "(12) ". Dropped: it is the
        # label's job, and a chunk should not open on a bare number.
        text = re.sub(r"^\(\d+\)\s*", "", _body_text(div))
        units.append(
            _build_unit(
                metadata,
                kind="recital",
                number=number,
                label=f"considérant ({number})",
                heading=None,
                breadcrumb=["Préambule"],
                text=text,
            )
        )
    return units


def _division_crumb(division: Tag) -> str:
    """One breadcrumb step: the division's label plus its heading."""
    label_tag = division.find("p", recursive=False)
    label = inline_text(label_tag) if label_tag else ""
    heading_tag = child_with_class(division, "eli-title", "div")
    heading = inline_text(heading_tag) if heading_tag else ""
    return f"{label} — {heading}" if label and heading else label or heading


def _parse_article(
    div: Tag, metadata: ActMetadata, breadcrumb: list[str]
) -> CorpusUnit:
    number = ARTICLE_ID.match(div["id"]).group(1)
    label_tag = child_with_class(div, "oj-ti-art")
    heading_tag = child_with_class(div, "eli-title", "div")
    return _build_unit(
        metadata,
        kind="article",
        number=number,
        # The published heading says "Article premier" for article 1; the label
        # is rebuilt from the number so every citation reads the same way.
        label=f"article {number}",
        heading=inline_text(heading_tag) if heading_tag else None,
        breadcrumb=breadcrumb,
        text=_body_text(div, label_tag, heading_tag),
    )


def parse_articles(soup: BeautifulSoup, metadata: ActMetadata) -> list[CorpusUnit]:
    """The enacting terms, walked depth-first so each article keeps the
    titles, chapters and sections it sits under."""
    units: list[CorpusUnit] = []

    def walk(node: Tag, breadcrumb: list[str]) -> None:
        for child in node.find_all("div", recursive=False):
            identifier = child.get("id", "")
            last_segment = identifier.rsplit(".", 1)[-1]
            if ARTICLE_ID.match(last_segment):
                units.append(_parse_article(child, metadata, breadcrumb))
            elif last_segment.startswith(DIVISION_PREFIXES):
                walk(child, [*breadcrumb, _division_crumb(child)])

    walk(soup.find("div", id="enc_1"), [])
    return units


def parse_annexes(soup: BeautifulSoup, metadata: ActMetadata) -> list[CorpusUnit]:
    """The annexes, each its own container next to the act's body.

    They hold operative content — Annex I of the directive is the list of
    payment services the whole act is scoped on — so they are indexed like
    anything else.
    """
    units = []
    for div in soup.find_all("div", id=ANNEX_ID):
        number = ANNEX_ID.match(div["id"]).group(1)
        label_tag = child_with_class(div, "oj-doc-ti")
        # The annex heading is a plain styled paragraph: the group title of a
        # list annex, the table title of a tabular one.
        heading_tag = child_with_class(div, "oj-ti-grseq-1") or child_with_class(
            div, "oj-ti-tbl"
        )
        units.append(
            _build_unit(
                metadata,
                kind="annex",
                number=number,
                label=f"annexe {number}",
                heading=inline_text(heading_tag) if heading_tag else None,
                breadcrumb=[],
                text=_body_text(div, label_tag, heading_tag),
            )
        )
    return units


def parse_act(soup: BeautifulSoup, celex: str) -> ParsedAct:
    """One act in, its citable units out, in reading order."""
    metadata = parse_metadata(soup, celex)
    return ParsedAct(
        metadata=metadata,
        units=[
            *parse_recitals(soup, metadata),
            *parse_articles(soup, metadata),
            *parse_annexes(soup, metadata),
        ],
    )


def parse_corpus(celex: str) -> ParsedAct:
    return parse_act(load_corpus(celex), celex)
