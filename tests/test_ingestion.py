"""Tests for the DSP2 corpus parser.

Run: uv run pytest -q

Two layers, on purpose:

* `tests/fixtures/mini_act.xhtml` is a hand-cut miniature of the real
  publisher markup. It is committed, so these tests run anywhere — including
  CI, where `data/` does not exist — and they pin the *rules*: how a list
  table becomes "a) ...", what a footnote callout does, where a breadcrumb
  comes from.
* The real corpus tests are skipped when the two downloaded files are absent.
  They pin the *facts* the miniature cannot: 117 articles, 113 recitals, and
  no unit left empty by a markup shape the miniature does not contain.
"""

from datetime import date
from pathlib import Path

import pytest

from rag_dsp2.ingestion.dsp2_corpus import (
    CELEXES,
    corpus_path,
    parse_act,
    parse_corpus,
    parse_xhtml,
)
from rag_dsp2.ingestion.xhtml_text import inline_text, normalize, render_children

FIXTURE = Path(__file__).parent / "fixtures" / "mini_act.xhtml"

# What the real acts contain, counted on the published text. These numbers are
# the regression net: a parse that silently skips a shape changes them.
REAL_COUNTS = {
    "32015L2366": {"recital": 113, "article": 117, "annex": 2},
    "32018R0389": {"recital": 30, "article": 38, "annex": 1},
}

corpus_available = pytest.mark.skipif(
    not all(corpus_path(celex).exists() for celex in CELEXES),
    reason="corpus not downloaded; run scripts/fetch_corpus.py",
)


# ----- The miniature act -----


@pytest.fixture
def mini_act():
    return parse_act(parse_xhtml(FIXTURE.read_text(encoding="utf-8")), "32015L2366")


def test_metadata_is_read_off_the_title_block(mini_act):
    metadata = mini_act.metadata
    assert metadata.short_name == "DSP2"
    assert metadata.title == "DIRECTIVE MINIATURE (UE) 2015/2366"
    # Neither the date line nor the EEA boilerplate belongs to the subject.
    assert metadata.subject == "concernant les services de paiement"
    assert metadata.adopted_on == date(2015, 11, 25)
    assert metadata.published_on == date(2015, 12, 23)
    assert metadata.oj_reference == "L 337/35"


def test_units_come_out_in_reading_order(mini_act):
    assert [unit.reference for unit in mini_act.units] == [
        "DSP2-rct-1",
        "DSP2-rct-2",
        "DSP2-art-1",
        "DSP2-art-2",
        "DSP2-anx-I",
    ]


def test_citations_are_left_out_of_the_recitals(mini_act):
    """The citations ("vu le traité...") are preamble furniture, not units."""
    assert all(unit.kind != "recital" or "traité" not in unit.text for unit in mini_act.units)


def test_a_recital_drops_its_own_number_and_its_footnote_callout(mini_act):
    recital = mini_act.by_reference("DSP2-rct-1")
    # "(1)" is the label's job: a chunk must not open on a bare number.
    assert recital.text == "Le règlement (CE) n° 924/2009 du Conseil, a progressé."
    assert recital.label == "considérant (1)"
    assert recital.breadcrumb == ["Préambule"]


def test_an_article_keeps_its_list_structure(mini_act):
    article = mini_act.by_reference("DSP2-art-1")
    assert article.text.splitlines() == [
        "1. La présente directive fixe les règles suivantes:",
        "a) les règles générales, à savoir:",
        "    i) la première;",  # nested list table, indented one level
        "b) les règles particulières.",
    ]


def test_an_article_label_is_rebuilt_from_its_number(mini_act):
    """The publisher writes "Article premier"; every citation must read alike."""
    article = mini_act.by_reference("DSP2-art-1")
    assert article.label == "article 1"
    assert article.heading == "Objet"
    assert article.citation == "DSP2, article 1 — Objet"
    assert "Article premier" not in article.text


def test_an_article_carries_the_divisions_it_sits_under(mini_act):
    article = mini_act.by_reference("DSP2-art-2")
    assert article.breadcrumb == [
        "TITRE II — AUTHENTIFICATION",
        "CHAPITRE 1 — Dispositions communes",
        "Section 1 — Règles générales",
    ]


def test_an_annex_keeps_its_table_as_rows(mini_act):
    annex = mini_act.by_reference("DSP2-anx-I")
    assert annex.heading == "SEUILS"
    assert annex.text.splitlines() == [
        "Valeur-seuil | Taux de fraude",
        "500 EUR | 0,01",
    ]


def test_the_footnote_part_is_dropped(mini_act):
    assert all("JO L 266" not in unit.text for unit in mini_act.units)


# ----- The renderer, on its own -----


def test_normalize_collapses_the_layout_whitespace():
    assert normalize("du\n   Conseil\xa0;") == "du Conseil ;"


def test_normalize_closes_the_gap_left_by_a_dropped_callout():
    assert normalize("du Conseil , le") == "du Conseil, le"


def test_the_numero_superscript_is_glued_back_to_its_word():
    html = '<p>le règlement (CE) n<span class="oj-super">o</span> 924/2009</p>'
    assert inline_text(parse_xhtml(html).p) == "le règlement (CE) n° 924/2009"


def test_a_superscript_that_is_not_a_numero_is_kept_as_is():
    html = '<p>Article 1<span class="oj-super">er</span>, paragraphe 1</p>'
    assert inline_text(parse_xhtml(html).p) == "Article 1er, paragraphe 1"


def test_loose_text_with_no_paragraph_around_it_still_becomes_a_block():
    """Annex I of the directive drops bare `<span>`s straight into a cell."""
    html = "<div><span>Les services permettant de verser des espèces.</span></div>"
    assert render_children(parse_xhtml(html).div) == [
        "Les services permettant de verser des espèces."
    ]


# ----- The real corpus -----


@corpus_available
@pytest.mark.parametrize("celex", CELEXES)
def test_the_real_act_yields_the_expected_number_of_units(celex):
    act = parse_corpus(celex)
    counts = {kind: len(act.of_kind(kind)) for kind in REAL_COUNTS[celex]}
    assert counts == REAL_COUNTS[celex]


@corpus_available
@pytest.mark.parametrize("celex", CELEXES)
def test_no_real_unit_comes_out_empty(celex):
    """An empty unit means a markup shape the renderer walked straight past."""
    act = parse_corpus(celex)
    assert [unit.reference for unit in act.units if not unit.text.strip()] == []


@corpus_available
@pytest.mark.parametrize("celex", CELEXES)
def test_no_real_unit_keeps_a_layout_artefact(celex):
    """No no-break space, no curly apostrophe, no un-glued "n o"."""
    act = parse_corpus(celex)
    for unit in act.units:
        assert "\xa0" not in unit.text, unit.reference
        assert "’" not in unit.text, unit.reference
        assert "n o " not in unit.text, unit.reference


@corpus_available
def test_the_article_on_authentication_is_parsed_whole():
    """Article 97 is the one the RAG exists to answer about: spot-check it."""
    article = parse_corpus("32015L2366").by_reference("DSP2-art-97")
    assert article.heading == "Authentification"
    assert article.breadcrumb[0].startswith("TITRE IV")
    assert article.breadcrumb[-1] == (
        "CHAPITRE 5 — Risques opérationnels et de sécurité et authentification"
    )
    assert article.text.startswith(
        "1. Les États membres veillent à ce qu'un prestataire de services de paiement"
    )
    assert "b) initie une opération de paiement électronique;" in article.text


@corpus_available
def test_the_annex_listing_the_payment_services_is_parsed():
    annex = parse_corpus("32015L2366").by_reference("DSP2-anx-I")
    assert annex.heading == "SERVICES DE PAIEMENT"
    # The heading is read once, as the heading — not left in the body too.
    assert not annex.text.startswith("SERVICES DE PAIEMENT")
    assert "1. Les services permettant de verser des espèces" in annex.text
