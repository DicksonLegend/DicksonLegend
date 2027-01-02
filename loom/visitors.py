"""The visitors' cloth. Anyone can add one stitch a day by opening an issue titled "stitch: indigo".

Run with no settings to redraw it. In the workflow, TITLE and VISITOR hold the issue's title and author.
"""
import datetime as dt
import json
import os
import pathlib
import re

import fabric
from chase import board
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
    size, left, top = 28, 20, 62
    w, h = COLUMNS * size, ROWS * size
    r = fabric.rng(3)
    out = [fabric.defs(still=False), board(theme, left, top, w, h, size / 2, "v")]
    count = f"{len(book)} stitch" + ("" if len(book) == 1 else "es")
    out.append(write(count, 20, 40, 29, theme["ink"], "head"))
    note = f"Latest by {book[-1]['by']}" if book else "Yours could be the first"
    out.append(write(note, 580, 39, 21, theme["soft"], "body", "end"))
    for i in range(min(len(shown) + 1, FULL)):
        x, y = left + i % COLUMNS * size, top + i // COLUMNS * size
        if i < len(shown):
            out.append(fabric.crosses(r, [(x + 6, y + 6)], 16, theme["dye"][THREADS.index(shown[i]["thread"])], 5.4))
        else:
            out.append(fabric.border(r, x, y, size, size, theme["dye"][3], 3.5, long=5, gap=3.5, width=2))
    return svg(566, top + h + 8, f"The visitors' cloth: {count} so far. {note}.", "".join(out), 17)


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
