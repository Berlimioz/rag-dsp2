"""Schemas for the parsed DSP2 corpus.

One `CorpusUnit` is one citable piece of an act: an article, a recital or an
annex. It is the unit the chunker cuts and the unit the answer will cite, so
it carries everything a citation needs — which act, which number, which
heading, and where it sits in the act's hierarchy.
"""

from datetime import date
from typing import Literal

from pydantic import BaseModel

UnitKind = Literal["recital", "article", "annex"]

# Short code used in every reference, per CELEX number. Not derivable from the
# document: it is the name practitioners actually use.
SHORT_NAMES = {
    "32015L2366": "DSP2",
    "32018R0389": "RTS-SCA",
}

KIND_CODES: dict[UnitKind, str] = {
    "recital": "rct",
    "article": "art",
    "annex": "anx",
}


class ActMetadata(BaseModel):
    celex: str  # EUR-Lex identifier, e.g. "32015L2366"
    short_name: str  # how we cite the act: "DSP2", "RTS-SCA"
    title: str  # "DIRECTIVE (UE) 2015/2366 DU PARLEMENT EUROPÉEN ET DU CONSEIL"
    subject: str  # "concernant les services de paiement dans le marché intérieur..."
    adopted_on: date | None  # the "du 25 novembre 2015" line
    published_on: date | None  # Official Journal date, from the page header
    oj_reference: str | None  # Official Journal page, e.g. "L 337/35"


class CorpusUnit(BaseModel):
    celex: str  # source file reference
    short_name: str  # source file short name
    reference: str  # stable id, e.g. "DSP2-art-5" — what an answer cites
    kind: UnitKind
    number: str  # as the act numbers it: "5", "12", "I"
    label: str  # "Article 5", "considérant (12)", "ANNEXE I"
    heading: str | None  # the article's or annex's own heading, if any
    breadcrumb: list[str]  # ["TITRE II — ...", "CHAPITRE 1 — ...", "Section 1 — ..."]
    text: str

    @property
    def citation(self) -> str:
        """Human-readable source line, to be shown next to an answer."""
        citation = f"{self.short_name}, {self.label}"
        return f"{citation} — {self.heading}" if self.heading else citation


class ParsedAct(BaseModel):
    metadata: ActMetadata
    units: list[CorpusUnit]

    def of_kind(self, kind: UnitKind) -> list[CorpusUnit]:
        return [unit for unit in self.units if unit.kind == kind]

    def by_reference(self, reference: str) -> CorpusUnit | None:
        return next((u for u in self.units if u.reference == reference), None)
