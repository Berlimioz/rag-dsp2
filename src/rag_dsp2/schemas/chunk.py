from pydantic import BaseModel


class Chunk(BaseModel):
    """One embeddable, citable piece of a unit."""

    reference: str  # "DSP2-art-5#2" — the unit's reference plus an ordinal
    index: int  # position among the unit's chunks, in reading order
    citation: str  # the unit's citation line, copied for display
    text: str  # the legal text, lead-ins restored
