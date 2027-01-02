"""Bug against Legend: a bug eats a year of contributions while a needle sews them back.

Run: python loom/chase.py
"""
from lettering import write
from threads import fetch
from weave import DAY_STEPS, IMAGES, THEMES, dye, svg

SPEED = 150     # pixels a second
GAP = 250       # how far the needle runs behind the bug


def route(cells, pitch, left, right):
    """Visit every busy day in order, moving only along the gaps of the grid."""
    points = [(left - 40, cells[0][1])]
    eaten = []
    length = 0

    def go(x, y):
        nonlocal length
        px, py = points[-1]
        if (x, y) != (px, py):
            length += abs(x - px) + abs(y - py)
            points.append((x, y))

    todo = list(cells)
    while todo:
        px, py = points[-1]
        # Stay inside the earliest few weeks left, and take the nearest day there.
        edge = (todo[0][3], todo[0][0] + pitch * 1.5)
        near = [c for c in todo if (c[3], c[0]) <= edge]
        cell = min(near, key=lambda c: abs(c[0] - px) + abs(c[1] - py))
        todo.remove(cell)
        go(cell[0], py)
        go(cell[0], cell[1])
        eaten.append((cell, length))
    go(right + 40 + GAP, points[-1][1])
    return points, eaten, length


def frames(points, length, total, delay):
    """Keyframes that walk the points at one steady speed, starting `delay` pixels late."""
    out, run = [], 0
    for i, (x, y) in enumerate(points):
        if i:
            px, py = points[i - 1]
            turn = (0 if x > px else 180) if y == py else (90 if y > py else -90)
            # Face the new way at the corner, then go.
            out.append((run + .1, px, py, turn))
            run += abs(x - px) + abs(y - py)
            out.append((run, x, y, turn))
    first, last = out[0], out[-1]
    text = [f"0%{{transform:translate({first[1]}px,{first[2]}px) rotate({first[3]}deg)}}"]
    for d, x, y, turn in out:
        text.append(f"{100 * (d + delay) / total:.3f}%{{transform:translate({x}px,{y}px) rotate({turn}deg)}}")
    text.append(f"100%{{transform:translate({last[1]}px,{last[2]}px) rotate({last[3]}deg)}}")
    return "".join(text)


def draw(theme, weeks, rows_of, pitch, left, top, band, size, label, score):
    w, h = size
    box = pitch - 3
    back, busy = [], []
    for i, week in enumerate(weeks):
        row, col = divmod(i, rows_of)
        for d, (_, n) in enumerate(week):
            if n is None:
                continue
            x, y = left + col * pitch, top + row * band + d * pitch
            back.append(f"M{x} {y}h{box}v{box}h-{box}z")
            if n:
                busy.append((x + box / 2, y + box / 2, n, row))
    points, eaten, length = route(busy, pitch, 0, w)
    total = length + GAP
    time = total / SPEED
    rules, squares = [], []
    for k, ((x, y, n, _), at) in enumerate(eaten):
        gone, sewn = 100 * at / total, 100 * (at + GAP) / total
        rules.append(f"@keyframes c{k}{{0%,{gone:.3f}%{{transform:none}}{gone + .15:.3f}%,{sewn:.3f}%{{transform:scale(0)}}{sewn + .3:.3f}%{{transform:scale(1.35)}}{sewn + .6:.3f}%,100%{{transform:none}}}}.c{k}{{animation-name:c{k}}}")
        squares.append(f'<rect class="c c{k}" x="{x - box / 2}" y="{y - box / 2}" width="{box}" height="{box}" rx="2" fill="{dye(theme, n, DAY_STEPS, "bare")}"/>')
    trail = "M" + "L".join(f"{x} {y}" for x, y in points)
    tail = 150
    style = f"""<style>
.c{{transform-box:fill-box;transform-origin:center;animation:{time:.1f}s linear infinite}}
.bug{{animation:bug {time:.1f}s linear infinite}}.pin{{animation:pin {time:.1f}s linear infinite}}
.legs{{animation:scuttle .22s steps(2) infinite}}
.trail{{animation:trail {time:.1f}s linear infinite}}
@keyframes scuttle{{50%{{transform:scaleY(.72)}}}}
@keyframes bug{{{frames(points, length, total, 0)}}}
@keyframes pin{{{frames(points, length, total, GAP)}}}
@keyframes trail{{0%{{stroke-dashoffset:{tail + GAP}}}100%{{stroke-dashoffset:{tail + GAP - total}}}}}
{"".join(rules)}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}.bug{{transform:translate({w * .62:.0f}px,{top - 14}px)}}.pin{{transform:translate({w * .45:.0f}px,{top - 14}px)}}.trail{{opacity:0}}}}
</style>"""
    bug = (f'<g class="bug"><g class="legs"><path d="M-7 -12l3 6M1 -13v6M9 -11l-3 6M-7 12l3 -6M1 13v-6M9 11l-3 -6" stroke="{theme["ink"]}" stroke-width="2.4" stroke-linecap="round"/></g>'
           f'<circle cx="11" r="6" fill="{theme["ink"]}"/><path d="M14 -4q5 -6 9 -5M14 4q5 6 9 5" stroke="{theme["ink"]}" stroke-width="1.8" fill="none" stroke-linecap="round"/>'
           f'<ellipse cx="0" rx="12.5" ry="9.5" fill="{theme["dye"][2]}"/><path d="M-12 0H11" stroke="{theme["ink"]}" stroke-width="1.8"/>'
           f'<g fill="{theme["ink"]}"><circle cx="-4" cy="-4.6" r="2.1"/><circle cx="-4" cy="4.6" r="2.1"/><circle cx="4" cy="-4.4" r="1.8"/><circle cx="4" cy="4.4" r="1.8"/></g></g>')
    needle = (f'<g class="pin"><path d="M-30 0Q-30 -5 -22 -4L22 0L-22 4Q-30 5 -30 0z" fill="{theme["steel"]}" stroke="{theme["ink"]}" stroke-width="1.4"/>'
              f'<path d="M-26 0h8" stroke="{theme["ink"]}" stroke-width="2.4" stroke-linecap="round"/></g>')
    body = (style + f'<path d="{"".join(back)}" fill="{theme["bare"]}"/>' + "".join(squares)
            + f'<path class="trail" d="{trail}" fill="none" stroke="{theme["dye"][3]}" stroke-width="4" stroke-linejoin="round" stroke-dasharray="{tail} {total * 2:.0f}"/>'
            + bug + needle + score)
    return svg(w, h, label, body)


def main():
    days = fetch()
    lead = (days[0][0].weekday() + 1) % 7
    padded = [(None, None)] * lead + days
    weeks = [padded[i:i + 7] for i in range(0, len(padded), 7)][-53:]
    total = sum(n for _, n in days)
    label = f"Bug against Legend. A bug eats my {total} contributions and a needle sews them all back."
    IMAGES.mkdir(exist_ok=True)
    for name, theme in THEMES.items():
        ink, soft = theme["ink"], theme["soft"]
        score = (write("Bug", 23, 44, 34, theme["dye"][2], "big") + write("0", 110, 44, 34, ink, "big")
                 + write(str(total), 977, 44, 34, ink, "big", "end")
                 + write("Legend", 885, 44, 34, theme["dye"][1], "big", "end")
                 + write("It eats my commits. I sew them back.", 480, 42, 20, soft, "body", "middle"))
        (IMAGES / f"chase-wide-{name}.svg").write_text(
            draw(theme, weeks, 53, 18, 23, 84, 0, (1000, 226), label, score))
        score = (write("Bug 0", 18, 36, 27, theme["dye"][2], "big")
                 + write(f"Legend {total}", 382, 36, 27, theme["dye"][1], "big", "end")
                 + write("It eats my commits. I sew them back.", 18, 66, 18, soft))
        (IMAGES / f"chase-tall-{name}.svg").write_text(
            draw(theme, weeks[-52:], 26, 14, 18, 96, 122, (400, 330), label, score))


if __name__ == "__main__":
    main()
