"""Turn EUR-Lex XHTML fragments into plain text fit for retrieval.

The Official Journal converter (CONVEX) is a *typesetter*, not a semantic
encoder. Two of its habits have to be undone before the text is worth
embedding:

* **Legal lists are borderless tables.** One `<table>` per item, the leading
  cells holding the marker ("a)", "1.", "i)") and the last one the content —
  which may itself hold another list table. Real data tables are the ones
  carrying `class="oj-table"`; that class is the only reliable way to tell a
  list from a table.
* **Footnote callouts and superscripts sit inline.** `(28)` anchors would be
  read as text, and `n<span class="oj-super">o</span> 1093/2010` would come out
  as "n o 1093/2010" unless the superscript is glued back to its word.

Everything is rendered as a list of text blocks (one per paragraph or per list
row), so the caller decides how to join them.
"""

import re

from bs4 import NavigableString, Tag

INDENT = "    "

# Inline-level tags: their text belongs to the paragraph being built, they
# never start a block of their own.
INLINE_TAGS = frozenset({"a", "b", "br", "em", "font", "i", "span", "strong", "sup", "u"})

# Characters the converter uses for layout and that only hurt tokenisation.
# The curly apostrophe is normalised too: the directive uses U+2019 and the
# delegated regulation uses U+0027 for the same elision, and Postgres'
# `french` text-search configuration only strips the ASCII one.
_REPLACEMENTS = {
    "\xa0": " ",  # no-break space
    "\u202f": " ",  # narrow no-break space
    "\u2009": " ",  # thin space
    "\u200b": "",  # zero-width space
    "\xad": "",  # soft hyphen
    "\u2019": "'",  # curly apostrophe
}


def normalize(text: str) -> str:
    """Collapse the converter's layout whitespace into single spaces."""
    for old, new in _REPLACEMENTS.items():
        text = text.replace(old, new)
    text = re.sub(r"\s+", " ", text)
    # Dropping a footnote callout leaves the space that preceded it: "du
    # Conseil (28), le" becomes "du Conseil , le". French takes no space
    # before these three, so closing the gap is safe here.
    return re.sub(r" +([,.)])", r"\1", text).strip()


def classes(tag: Tag) -> list[str]:
    """`class` as a list of names, whichever bs4 parser built the tree.

    Beware: the XML parser keeps `class` as a single string, so bs4's own
    `class_="oj-super"` filter misses `class="oj-super oj-note-tag"`. Every
    class test in this package goes through here instead.
    """
    value = tag.get("class") or []
    return value.split() if isinstance(value, str) else list(value)


def has_class(tag: Tag, name: str) -> bool:
    return name in classes(tag)


def class_filter(name: str):
    """A `class_=` matcher for `find`/`find_all` that works in both modes."""

    def matches(value) -> bool:
        if value is None:
            return False
        names = value.split() if isinstance(value, str) else value
        return name in names

    return matches


def child_with_class(node: Tag, name: str, tag_name: str = "p") -> Tag | None:
    """The first *direct* child of `node` carrying this class."""
    return next(
        (child for child in node.find_all(tag_name, recursive=False) if has_class(child, name)),
        None,
    )


def is_footnote_anchor(tag: Tag) -> bool:
    """A callout like `(28)` pointing at the footnote part of the document."""
    if tag.name != "a":
        return False
    return any(has_class(span, "oj-note-tag") for span in tag.find_all("span"))


def _inline_parts(node: Tag) -> str:
    """Flatten an inline subtree, keeping the source whitespace.

    Not normalised on purpose: the caller normalises once, at the end, so that
    a superscript glued to its word ("n" + "o") does not get a space inserted
    between the two halves.
    """
    parts: list[str] = []
    for child in node.children:
        if isinstance(child, NavigableString):
            parts.append(str(child))
        elif is_footnote_anchor(child):
            continue  # a pointer to a citation, never an answer
        elif child.name == "span" and has_class(child, "oj-super"):
            raised = child.get_text(strip=True)
            # The only superscript carrying meaning: the "o" of "n° 1093/2010".
            parts.append("°" if raised == "o" else raised)
        elif child.name == "br":
            parts.append(" ")
        else:
            parts.append(_inline_parts(child))
    return "".join(parts)


def inline_text(node: Tag) -> str:
    """The text of one inline-level element, cleaned up."""
    return normalize(_inline_parts(node))


def _table_rows(table: Tag) -> list[Tag]:
    """The rows of this table only — never those of a nested one."""
    body = table.find("tbody", recursive=False)
    return (body or table).find_all("tr", recursive=False)


def _render_data_table(table: Tag, depth: int) -> list[str]:
    """A real table: one block per row, cells separated by pipes."""
    blocks = []
    for row in _table_rows(table):
        cells = [inline_text(cell) for cell in row.find_all("td", recursive=False)]
        if any(cells):
            blocks.append(INDENT * depth + " | ".join(cells))
    return blocks


def _render_list(table: Tag, depth: int) -> list[str]:
    """A list laid out as a table: marker cells, then the content cell."""
    blocks = []
    for row in _table_rows(table):
        cells = row.find_all("td", recursive=False)
        if not cells:
            continue
        markers = [inline_text(cell) for cell in cells[:-1]]
        marker = " ".join(part for part in markers if part)
        # The content cell may open a nested list, hence the deeper indent.
        body = render_children(cells[-1], depth + 1)
        prefix = INDENT * depth + (f"{marker} " if marker else "")
        if body:
            blocks.append(prefix + body[0].lstrip())
            blocks.extend(body[1:])
        elif marker:
            blocks.append(INDENT * depth + marker)
    return blocks


def render_element(tag: Tag, depth: int = 0) -> list[str]:
    """Render one block-level element into text blocks."""
    if tag.name == "p":
        if has_class(tag, "oj-note"):
            return []  # footnote body: bibliographic noise
        text = inline_text(tag)
        return [INDENT * depth + text] if text else []
    if tag.name == "table":
        if has_class(tag, "oj-table"):
            return _render_data_table(tag, depth)
        return _render_list(tag, depth)
    if tag.name in {"div", "tbody", "tr", "td", "ul", "ol", "li", "body"}:
        return render_children(tag, depth)
    return []  # col, hr, colgroup... pure layout


def render_children(node: Tag, depth: int = 0) -> list[str]:
    """Render the children of `node`, grouping loose inline text into blocks.

    Needed because the converter sometimes drops bare text or a bare `<span>`
    straight into a cell, with no paragraph around it (Annex I of the
    directive does exactly that).
    """
    blocks: list[str] = []
    pending: list[str] = []

    def flush() -> None:
        text = normalize("".join(pending))
        pending.clear()
        if text:
            blocks.append(INDENT * depth + text)

    for child in node.children:
        if isinstance(child, NavigableString):
            pending.append(str(child))
        elif child.name in INLINE_TAGS:
            pending.append("" if is_footnote_anchor(child) else _inline_parts(child))
        else:
            flush()
            blocks.extend(render_element(child, depth))
    flush()
    return blocks


def to_text(blocks: list[str]) -> str:
    """One block per line: the shape the chunker will cut."""
    return "\n".join(blocks)
