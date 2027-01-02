"""Bug against Legend: a bug eats a year of contributions while a needle sews them back.

Run: python loom/chase.py
"""
import fabric
from lettering import write
from threads import fetch
from weave import DAY_STEPS, IMAGES, THEMES, dye, svg


def board(theme, x, y, w, h, pitch, uid):
    """Evenweave linen, with a hole at each corner for the needle."""
    return (f'<defs><pattern id="e{uid}" width="{pitch}" height="{pitch}" patternUnits="userSpaceOnUse" patternTransform="translate({x} {y})">'
            f'<path d="M0 {pitch / 2}h{pitch}M{pitch / 2} 0v{pitch}" stroke="#fff" stroke-opacity=".09" stroke-width="{pitch * .5}"/>'
            f'<path d="M0 0h.01M{pitch} 0h.01M0 {pitch}h.01M{pitch} {pitch}h.01" stroke="{theme["grain"]}" stroke-width="{pitch * .3:.1f}" stroke-linecap="round"/></pattern></defs>'
            f'<rect x="{x - 2}" y="{y}" width="{w + 4}" height="{h + 3}" rx="2.5" fill="#000" fill-opacity=".16"/>'
            f'<rect x="{x - 2}" y="{y - 2}" width="{w + 4}" height="{h + 4}" rx="2.5" fill="{theme["linen"]}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#e{uid})"/>')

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
    offset, w, h = size
    box = pitch
    hand = fabric.rng(2)
    busy = []
    for i, week in enumerate(weeks):
        row, col = divmod(i, rows_of)
        for d, (_, n) in enumerate(week):
            if n is None:
                continue
            x, y = left + col * pitch, top + row * band + d * pitch
            if n:
                busy.append((x + box / 2, y + box / 2, n, row))
    points, eaten, length = route(busy, pitch, 0, w + offset)
    total = length + GAP
    time = total / SPEED
    rules, squares = [], []
    for k, ((x, y, n, _), at) in enumerate(eaten):
        gone, sewn = 100 * at / total, 100 * (at + GAP) / total
        rules.append(f"@keyframes c{k}{{0%,{gone:.3f}%{{transform:none}}{gone + .15:.3f}%,{sewn:.3f}%{{transform:scale(0)}}{sewn + .3:.3f}%{{transform:scale(1.35)}}{sewn + .6:.3f}%,100%{{transform:none}}}}.c{k}{{animation-name:c{k}}}")
        arm = pitch * .6
        squares.append(f'<g class="c c{k}">{fabric.crosses(hand, [(x - arm / 2, y - arm / 2)], arm, dye(theme, n, DAY_STEPS, "bare"), pitch * .2)}</g>')
    back = "".join(board(theme, left, top + i * band, min(rows_of, len(weeks)) * pitch, 7 * pitch, pitch, i) for i in range(-(-len(weeks) // rows_of)))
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
    dark = "#15172f"
    bug = (f'<defs><radialGradient id="shell" cx=".4" cy=".25" r=".9"><stop stop-color="#ff7d98"/><stop offset=".45" stop-color="#d42a55"/><stop offset="1" stop-color="#7d1233"/></radialGradient></defs>'
           f'<g class="bug"><ellipse cx="1" cy="2.5" rx="16" ry="11.500" fill="#000" fill-opacity=".25"/><g class="legs"><path d="M-7 -13l3 6M1 -14v6M9 -12l-3 6M-7 13l3 -6M1 14v-6M9 12l-3 -6" stroke="{theme["ink"]}" stroke-width="2" stroke-linecap="round"/></g>'
           f'<path d="M15 -3q5 -6 9 -5M15 3q5 6 9 5" stroke="{theme["ink"]}" stroke-width="1.6" fill="none" stroke-linecap="round"/><circle cx="11.500" r="6" fill="{dark}"/><circle cx="14" cy="-2.6" r="1.3" fill="#fff"/><circle cx="14" cy="2.6" r="1.3" fill="#fff"/>'
           f'<ellipse rx="13" ry="10" fill="url(#shell)"/><path d="M-13 0H11" stroke="{dark}" stroke-width="1.5"/>'
           f'<g fill="{dark}"><circle cx="-5" cy="-4.800" r="2.2"/><circle cx="-5" cy="4.800" r="2.2"/><circle cx="3.500" cy="-4.800" r="1.9"/><circle cx="3.500" cy="4.800" r="1.9"/></g><path d="M-6 -7.500Q0 -9.500 6 -7" stroke="#fff" stroke-opacity=".55" stroke-width="1.5" fill="none" stroke-linecap="round"/></g>')
    pin = f'<g class="pin">{fabric.needle(-30, 0, 0, 56)}</g>'
    body = (style + fabric.defs(still=False) + back + "".join(squares)
            + f'<path class="trail" d="{trail}" transform="translate(1 2)" fill="none" stroke="#000" stroke-opacity=".3" stroke-width="3.4" stroke-linejoin="round" stroke-dasharray="{tail} {total * 2:.0f}"/>'
            + f'<path class="trail" d="{trail}" fill="none" stroke="{theme["dye"][3]}" stroke-width="3.4" stroke-linejoin="round" stroke-dasharray="{tail} {total * 2:.0f}"/>'
            + bug + pin + score)
    return svg(w, h, label, body, offset)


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
        score = (write("Bug", 23, 44, 34, theme["dye"][2], "head") + write("0", 110, 44, 34, ink, "head")
                 + write(str(total), 977, 44, 34, ink, "head", "end")
                 + write("Legend", 885, 44, 34, theme["dye"][1], "head", "end")
                 + write("It eats my commits. I sew them back.", 480, 42, 20, soft, "body", "middle"))
        (IMAGES / f"chase-wide-{name}.svg").write_text(
            draw(theme, weeks, 53, 18, 23, 84, 0, (21, 958, 222), label, score))
        score = (write("Bug 0", 18, 36, 27, theme["dye"][2], "head")
                 + write(f"Legend {total}", 382, 36, 27, theme["dye"][1], "head", "end")
                 + write("It eats my commits. I sew them back.", 18, 66, 18, soft))
        (IMAGES / f"chase-tall-{name}.svg").write_text(
            draw(theme, weeks[-52:], 26, 14, 18, 96, 122, (16, 368, 326), label, score))


if __name__ == "__main__":
    main()
