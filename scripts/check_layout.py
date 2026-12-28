"""Check the rendered CVs using page coordinates in PDF points (origin at top left)."""
import os
import sys
from pathlib import Path

import pymupdf as pdf

MARGIN = 19 * 72 / 25.4
LABELS = {"DOI", "↗"}
EDITIONS = ("cv.pdf", "cv-standard.pdf", "cv-brief.pdf")


def lines_of(words):
    # Group by vertical position, not PDF blocks. Link symbols and dates
    # can be separate blocks a few points above or below the text.
    rows = []
    for word in sorted(words, key=lambda w: w[1]):
        if not rows or word[1] - rows[-1][0][1] > 4:
            rows.append([])
        rows[-1].append(word)
    return [sorted(row) for row in rows]


def text(row):
    return " ".join(w[4] for w in row)


def check_page(page, total):
    width, height = page.rect.width, page.rect.height
    rules = sorted(d["rect"].y0 for d in page.get_drawings()
                   if d["rect"].width > width * .75 and d["rect"].height < 2)
    footer = height - 58
    if not rules or abs(rules[-1] - footer) > 3:
        yield "error", "Missing or misplaced footer rule"
    else:
        footer = rules.pop()

    words = page.get_text("words")
    bottom = " ".join(w[4] for w in words if w[1] >= footer)
    if not bottom.endswith(f" {page.number + 1} of {total}"):
        yield "error", "Missing or incorrect page numbering"
    body = [w for w in words if w[1] < footer]
    if not body:
        yield "error", "Empty page"
        return
    if any(w[0] < MARGIN - 2 or w[2] > width - MARGIN + 2 or
           w[1] < MARGIN - 2 or w[3] > height - MARGIN + 12 for w in words):
        yield "error", "Text outside the CV margins"
    space = footer - max(w[3] for w in body)
    if space < 3:
        yield "error", "Body text touches the footer"
    elif space > 150:
        yield "warning", f"{space:.0f} pt unused above footer; review page break"

    rows = lines_of(body)
    if page.number and rows[0][0][0] > MARGIN + 12:
        yield "warning", "Indented first line; check for a split entry"
    titles = [span["bbox"][1] for block in page.get_text("dict", flags=0)["blocks"]
              for line in block.get("lines", []) for span in line["spans"]
              if 13 < span["size"] < 16]
    headings = {i for i, row in enumerate(rows)
                if any(abs(row[0][1] - y) < 3 for y in titles)}
    for i, row in enumerate(rows):
        label = text(row)
        if all(w[4] in LABELS for w in row):
            yield "error", f"Isolated link label at y={row[0][1]:.0f}: {label}"
        if label.startswith(("Appendix A:", "Appendix B:")) and i:
            yield "error", f"Appendix must start on a new page: {label}"

        # Ignore the contact columns and the gap between dates and entries.
        if page.number == 0 and rules and rules[0] < 85 and row[0][1] < 145:
            continue
        gaps = [b[0] - a[2] for a, b in zip(row, row[1:]) if a[0] > MARGIN + 22]
        if sum(g > 7 for g in gaps) >= 3:
            yield "warning", f"Stretched word spacing: {label[:65]}"

    # The first page has an extra rule under the name. Match each
    # section title by its 14.4 pt font, independently of the rule.
    for i, row in enumerate(rows):
        if i not in headings:
            continue
        name = text(row)
        y = min(w[1] for w in row)
        rule = next((r for r in rules if y < r < y + 23), None)
        if rule is None:
            yield "error", f"Missing section rule: {name}"
            continue
        if i:
            before = y - max(w[3] for w in rows[i - 1])
            if not 10 <= before <= 22:
                yield "warning", f"{before:.1f} pt before heading: {name}"
        if i + 1 == len(rows) or i + 1 in headings:
            yield "error", f"Heading without content: {name}"
        else:
            after = min(w[1] for w in rows[i + 1]) - rule
            if not 7 <= after <= 16:
                yield "error", f"{after:.1f} pt below rule: {name}"


def check(path):
    with pdf.open(path) as doc:
        if not len(doc):
            yield "error", "Empty PDF"
            return
        print(f"Checking {path.name} ({len(doc)} pages)")
        for page in doc:
            for level, message in check_page(page, len(doc)):
                yield level, f"page {page.number + 1}: {message}"
        for letter in "AB":
            hits = sum(len(page.search_for(f"Appendix {letter}:")) for page in doc)
            if hits != int(path.name == "cv.pdf"):
                yield "error", f"Missing, repeated or unexpected Appendix {letter}"


def main():
    failed = False
    summary = ["## CV layout checks", ""]
    for filename in EDITIONS:
        try:
            issues = list(check(Path(filename)))
        except (OSError, RuntimeError, ValueError) as exc:
            issues = [("error", f"Cannot read PDF: {exc}")]
        summary.append(f"- {filename} — {len(issues)} findings")
        for level, message in issues:
            failed |= level == "error"
            print(f"::{level} title={filename}::{message.replace('%', '%25')}")
            summary.append(f"  - {level}: {message}")
    print("\n".join(summary))
    if os.getenv("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf8") as stream:
            print("\n".join(summary), file=stream)
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
