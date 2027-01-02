"""The visitors' cloth. Anyone can add one stitch a day by opening an issue titled "stitch: indigo".

Run with no settings to redraw it. In the workflow, TITLE and VISITOR hold the issue's title and author.
"""
import datetime as dt
import json
import os
import pathlib
import random
import re

from lettering import write
from weave import IMAGES, THEMES, svg

BOOK = pathlib.Path(__file__).parent / "visitors.json"
THREADS = ["indigo", "leaf", "madder", "turmeric"]
COLUMNS, ROWS = 20, 6
FULL = COLUMNS * ROWS


def add(book, title, visitor, today):
    """Add a stitch if the request is a fair one. Returns the reply for the visitor."""
    asked = re.fullmatch(r"stitch:\s*([a-z]+)", title.strip().lower())
    if not asked or asked[1] not in THREADS:
        return "I don't have that thread. Please pick indigo, leaf, madder or turmeric."
    if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", visitor):
        return "I couldn't read your username, so I left the cloth alone."
    if any(s["by"] == visitor and s["on"] == today for s in book):
        return "You've already added a stitch today. Come back tomorrow for another."
    book.append({"thread": asked[1], "by": visitor, "on": today})
    return f"Stitched! You added number {len(book)}, in {asked[1]}. The cloth on my profile updates within a few minutes. Thank you, {visitor}."


def draw(theme, book):
    shown = book[-(len(book) % FULL or FULL):] if book else []
    size, left, top = 28, 20, 66
    out = []
    count = f"{len(book)} stitch" + ("" if len(book) == 1 else "es")
    out.append(write(count, 20, 40, 29, theme["ink"], "big"))
    note = f"Latest by {book[-1]['by']}" if book else "Yours could be the first"
    out.append(write(note, 580, 39, 19, theme["soft"], "body", "end"))
    rng = random.Random(3)
    for i in range(FULL):
        x, y = left + i % COLUMNS * size, top + i // COLUMNS * size
        out.append(f'<rect x="{x + 1}" y="{y + 1}" width="{size - 2}" height="{size - 2}" rx="3" fill="{theme["bare"]}"/>')
        # Hand sewing is never quite straight.
        a, b, c, d = (rng.uniform(-1.6, 1.6) for _ in range(4))
        if i < len(shown):
            colour = theme["dye"][THREADS.index(shown[i]["thread"])]
            out.append(f'<path d="M{x + 7 + a:.1f} {y + 7 + b:.1f}L{x + 21 + c:.1f} {y + 21 + d:.1f}M{x + 21 + b:.1f} {y + 7 + c:.1f}L{x + 7 + d:.1f} {y + 21 + a:.1f}" stroke="{colour}" stroke-width="6" stroke-linecap="round"/>')
        elif i == len(shown):
            out.append(f'<rect x="{x + 2.5}" y="{y + 2.5}" width="{size - 5}" height="{size - 5}" rx="3" fill="none" stroke="{theme["dye"][3]}" stroke-width="3" stroke-dasharray="5 4"/>')
    return svg(600, top + ROWS * size + 12, f"The visitors' cloth: {count} so far. {note}.", "".join(out))


def main():
    book = json.loads(BOOK.read_text()) if BOOK.exists() else []
    if os.environ.get("TITLE"):
        today = dt.datetime.now(dt.timezone.utc).date().isoformat()
        reply = add(book, os.environ["TITLE"], os.environ.get("VISITOR", ""), today)
        pathlib.Path(os.environ.get("REPLY", "reply.txt")).write_text(reply)
        print(reply)
    BOOK.write_text("[\n" + ",\n".join(json.dumps(s) for s in book) + "\n]\n" if book else "[]\n")
    for name, theme in THEMES.items():
        (IMAGES / f"visitors-{name}.svg").write_text(draw(theme, book))


if __name__ == "__main__":
    main()
