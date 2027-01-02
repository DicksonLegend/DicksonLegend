"""Weaves the profile picture: a messy chart whose lines fall into a cloth of real contributions.

Lengthwise threads are weeks, crosswise threads are days. Run: python loom/weave.py
"""
import pathlib
import random

import fabric
from lettering import write
from threads import fetch

IMAGES = pathlib.Path(__file__).parent.parent / "images"

# Madras check colours: indigo, leaf, madder, turmeric.
THEMES = {
    "light": dict(ink="#1a1d45", soft="#5a5c7c", bare="#e9e4ee", warp0="#dcd6e5", linen="#ece7f0", grain="#d3ccdf",
                  dye=["#3546b4", "#0e8775", "#cf2855", "#f3ab1c"], tag="#1f2354", tagink="#fbf5ee", shade=.24),
    "dark": dict(ink="#f6f2fb", soft="#a9a8c8", bare="#2a2d55", warp0="#20234a", linen="#1f2247", grain="#14172f",
                 dye=["#6674f2", "#1cb69c", "#f24c79", "#f8ba35"], tag="#f3eef6", tagink="#1a1d45", shade=.34),
}
DAY_STEPS = (1, 3, 6, 10)     # contributions in a day that reach each dye
WEEK_STEPS = (1, 8, 18, 32)   # contributions in a week that reach each dye
MOODS = ["Touched grass", "Exam season", "In the zone", "Forgot dinner", "On fire"]
LINES = ["Confidence", "Sleep", "Bugs", "Ideas"]


def dye(theme, n, steps, bare):
    level = sum(n >= s for s in steps)
    return theme["dye"][level - 1] if level else theme[bare]


def flight(x0, x1, tops):
    """Keyframes for the shuttle: one pass per row, back and forth."""
    steps = []
    for i, y in enumerate(tops):
        a, b, flip = (x0, x1, 1) if i % 2 else (x1, x0, -1)
        start, end = 100 * i / len(tops), 100 * (i + 1) / len(tops)
        steps += [(f"{start:.2f}", a, y, flip), (f"{end - .4:.2f}", b, y, flip)]
    return steps


SHUTTLE = ('<g class="shuttle"><path d="M-36 0Q-16 -13 6 -12T36 0Q16 13 -6 12T-36 0z" transform="translate(1 5)" opacity=".25"/>'
           '<path d="M-36 0Q-16 -13 6 -12T36 0Q16 13 -6 12T-36 0z" fill="url(#wood)"/><path d="M-27 -4Q-12 -10 6 -9.500T26 -3" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="1.4"/>'
           '<rect x="-15" y="-6.500" width="30" height="13" rx="6" fill="#4a2a15"/><rect x="-11" y="-5" width="22" height="10" rx="3" fill="url(#dome)"/>'
           '<path d="M-7 -5v10M-3 -5v10M1 -5v10M5 -5v10" stroke="#8a5a10" stroke-opacity=".6"/></g>')


def css(rows, x0, x1, tops):
    shuttle = "".join(
        f".r{i}{{animation:{'ltr' if i % 2 else 'rtl'} .42s {2.3 + i * .26:.2f}s cubic-bezier(.5,0,.3,1) both}}"
        for i in range(rows))
    fly = "".join(
        f"{pct}%{{transform:translate({x}px,{y}px) scaleX({flip})}}" for pct, x, y, flip in flight(x0, x1, tops))
    return f"""<style>
.line{{stroke-dasharray:1;animation:draw 2.4s ease-in-out both}}
{shuttle}
.shuttle{{opacity:0;animation:fly {rows * .26 + .16:.2f}s 2.3s linear}}
@keyframes fly{{0%,100%{{opacity:1}}{fly}}}
.twist{{animation:show .6s 2.7s both}}
@keyframes show{{from{{opacity:0}}}}
.tag{{transform-box:fill-box;transform-origin:50% 0;animation:swing 1.5s {2.4 + rows * .26:.2f}s both}}
@keyframes draw{{from{{stroke-dashoffset:1}}to{{stroke-dashoffset:0}}}}
@keyframes ltr{{from{{clip-path:inset(0 100% 0 0)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes rtl{{from{{clip-path:inset(0 0 0 100%)}}to{{clip-path:inset(0 0 0 0)}}}}
@keyframes swing{{0%{{opacity:0;transform:translateY(-30px) rotate(-9deg)}}35%{{opacity:1;transform:rotate(6deg)}}65%{{transform:rotate(-3deg)}}100%{{transform:none}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>"""


def cloth(theme, weeks, x, y, cell, thread, uid, first_row=0):
    """One piece of cloth, with its fringe and month names."""
    cw, ch = cell
    w, h = len(weeks) * cw, 7 * ch
    out = [f'<defs><pattern id="w{uid}" width="{2 * thread}" height="{2 * thread}" patternUnits="userSpaceOnUse" '
           f'patternTransform="translate({x} {y})"><path fill="#fff" d="M0 0h{thread}v{thread}H0zM{thread} {thread}h{thread}v{thread}h-{thread}z"/></pattern>'
           f'<mask id="m{uid}" maskUnits="userSpaceOnUse" x="{x}" y="{y}" width="{w}" height="{h}"><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#w{uid})"/></mask>'
           # Light along the top of each thread and shade where it dives under, so threads look round.
           f'<pattern id="s{uid}" width="{2 * thread}" height="{2 * thread}" patternUnits="userSpaceOnUse" patternTransform="translate({x} {y})">'
           + "".join(f'<path d="M{i} {j + thread * .32:.2f}h{thread}M{i + thread * 1.32:.2f} {j}v{thread}" stroke="#fff" stroke-opacity=".2" stroke-width="{thread * .26:.2f}"/>'
                     f'<path d="M{i} {j + thread * .93:.2f}h{thread}M{i + thread * 1.93:.2f} {j}v{thread}" stroke="#05061a" stroke-opacity="{theme["shade"]}" stroke-width="{thread * .15:.2f}"/>'
                     f'<path d="M{i + thread * .06:.2f} {j}v{thread}M{i + thread * .94:.2f} {j}v{thread}M{i + thread} {j + thread * .06:.2f}h{thread}M{i + thread} {j + thread * .94:.2f}h{thread}" stroke="#05061a" stroke-opacity="{theme["shade"] * .7:.2f}" stroke-width="{thread * .12:.2f}"/>'
                     for i, j in ((0, 0), (-thread, thread), (thread, thread)))
           + '</pattern></defs>']
    out.append(f'<path d="M{x + 2} {y + 2}h{w - 4}v{h + 3}h-{w - 4}z" fill="#000" fill-opacity=".16"/>')
    out.append('<g class="warp">')
    for i, week in enumerate(weeks):
        colour = dye(theme, sum(n for _, n in week if n), WEEK_STEPS, "warp0")
        out.append(f'<rect x="{x + i * cw}" y="{y - thread}" width="{cw}" height="{h + thread}" fill="{colour}"/>')
        knots = "".join(
            f"M{x + i * cw + (k + .5) * thread:.1f} {y + h}q{random.uniform(-2, 2):.1f} 7 {random.uniform(-2.5, 2.5):.1f} {random.uniform(9, 18):.1f}"
            for k in range(round(cw / thread)))
        out.append(f'<path d="{knots}" stroke="{colour}" stroke-width="{thread * .5:.1f}" stroke-linecap="round" fill="none"/>')
    out.append("</g>")
    for d in range(7):
        row, start = [], 0
        fills = [dye(theme, week[d][1], DAY_STEPS, "bare") if d < len(week) and week[d][1] is not None else None for week in weeks]
        for i in range(1, len(fills) + 1):
            if i == len(fills) or fills[i] != fills[start]:
                if fills[start]:
                    row.append(f'<rect x="{x + start * cw}" y="{y + d * ch}" width="{(i - start) * cw}" height="{ch}" fill="{fills[start]}"/>')
                start = i
        out.append(f'<g class="r{first_row + d}"><g mask="url(#m{uid})">{"".join(row)}</g></g>')
    out.append(f'<rect class="warp" x="{x}" y="{y}" width="{w}" height="{h}" fill="url(#s{uid})"/>')
    # No two hand-spun threads take the dye in quite the same way.
    uneven = {True: "", False: ""}
    for k in range(w // thread):
        uneven[random.random() < .5] += f"M{x + (k + .5) * thread:.0f} {y}v{h}" if random.random() < .45 else ""
    for k in range(h // thread):
        uneven[random.random() < .5] += f"M{x} {y + (k + .5) * thread:.0f}h{w}" if random.random() < .5 else ""
    out.append(f'<path class="warp" d="{uneven[True]}" stroke="#fff" stroke-opacity=".07" stroke-width="{thread}"/>'
               f'<path class="warp" d="{uneven[False]}" stroke="#000" stroke-opacity=".07" stroke-width="{thread}"/>')
    last = -99
    for i, week in enumerate(weeks):
        firsts = [date for date, _ in week if date and date.day == 1]
        if firsts and x + i * cw - last > 34 and i < len(weeks) - 1:
            last = x + i * cw
            out.append(write(firsts[0].strftime("%b"), last, y + h + 36, 15, theme["soft"], "bold"))
    return "".join(out)


def mess(theme, box, landing, y_cloth, thick):
    """Four badly behaved chart lines. Each ends by dropping into the cloth."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    shapes = {  # height of the line at even steps, 0 is the bottom of the chart
        "Ideas": [.15, .5, .3, .78, .42, .97, .6, .9],
        "Bugs": [.05, .72, .12, .9, .2, .66, .08, .5],
        "Sleep": [.95, .84, .88, .6, .64, .35, .3, .12],
        "Confidence": [.62, 1.0, .22, .1, .2, .36, .5, .7],
    }
    out = [f'<path d="M{x0} {y0 - 8}V{y1}H{x1}" fill="none" stroke="{theme["ink"]}" stroke-width="{thick * .5}" stroke-linecap="round" stroke-linejoin="round"/>']
    for k, name in enumerate(LINES):
        pts = [(x0 + 10 + (w - 30) * i / 7, y1 - h * v) for i, v in enumerate(shapes[name])]
        tx, (ex, ey) = landing[k], pts[-1]
        d = "M" + "L".join(f"{px:.0f} {py:.0f}" for px, py in pts)
        # Loop over the edge of the chart, then hang straight into the cloth.
        bend = ((ex, ey), (ex + 46, ey - 26), (tx, ey + 10), (tx, y_cloth - 56))
        d += "C{2:.0f} {3:.0f} {4:.0f} {5:.0f} {6:.0f} {7:.0f}".format(*(v for p in bend for v in p)) + f"V{y_cloth}"
        spun = fabric.twist(pts + fabric.curve(*bend)[1:] + [(tx, y_cloth)], thick)
        way = f'pathLength="1" style="animation-delay:{k * .16:.2f}s" fill="none" stroke-linecap="round" stroke-linejoin="round"'
        out.append(f'<path class="line" d="{d}" transform="translate(1 3)" {way} stroke="#000" stroke-opacity=".2" stroke-width="{thick}"/>'
                   f'<path class="line" d="{d}" {way} stroke="{theme["dye"][k]}" stroke-width="{thick}"/>'
                   f'<g class="twist"><path d="{spun}" transform="translate(.9 .5)" stroke="#05061a" stroke-opacity=".28" stroke-width="1.1"/><path d="{spun}" stroke="#fff" stroke-opacity=".3" stroke-width="1.1"/></g>')
    return "".join(out)


def tag(theme, x, y, w):
    """The legend itself, sewn on like a clothing label."""
    h, r = 134, fabric.rng(5)
    out = ['<g class="tag">' + fabric.cloth(r, x, y, w, h, theme["tag"], still=False, hem=0)
           + fabric.border(r, x, y, w, h, fabric.THREAD if theme["tagink"] == "#fbf5ee" else "#b98a2e", long=7, gap=4.5, width=1.8)]
    for k, name in enumerate(reversed(LINES)):
        yy = y + 33 + k * 25
        out.append(fabric.strand(f"M{x + 20} {yy}q7 -9 14 0t14 0", theme["dye"][3 - k], 4.6))
        out.append(write(name, x + 58, yy + 6, 18, theme["tagink"], "bold"))
    return "".join(out) + "</g>"


def key(theme, x, y, columns, step):
    out = [f'<defs><pattern id="k" width="12" height="12" patternUnits="userSpaceOnUse"><path d="M0 2h6M6 8h6M8 0v6M2 6v6" stroke="#fff" stroke-opacity=".25" stroke-width="1.6"/>'
           f'<path d="M0 5.6h6M6 11.6h6M11.6 0v6M5.6 6v6M0 0v6M6 0v6M6 6v6M12 6v6" stroke="#05061a" stroke-opacity="{theme["shade"]}"/></pattern></defs>']
    for i, mood in enumerate(MOODS):
        cx, cy = x + (i % columns) * step, y + (i // columns) * 32
        fill = theme["dye"][i - 1] if i else theme["bare"]
        out.append(f'<rect x="{cx}" y="{cy - 14}" width="24" height="24" rx="1.5" fill="#000" fill-opacity=".2"/>'
                   f'<svg x="{cx}" y="{cy - 17}" width="24" height="24" viewBox="0 0 24 24"><rect width="24" height="24" rx="1.5" fill="{fill}"/><rect width="24" height="24" rx="1.5" fill="url(#k)"/></svg>')
        out.append(write(mood, cx + 33, cy + 1, 17, theme["ink"], "bold"))
    return "".join(out)


def title(theme, x, y, size, gap):
    """The headline, with the last word cut from the cloth itself."""
    a, b, c, d = theme["dye"]
    thread = size / 16
    t = thread * 12
    out = [f'<defs><pattern id="madras" width="{t}" height="{t}" patternUnits="userSpaceOnUse">'
           f'<path fill="{c}" d="M0 0h{t}v{t}H0z"/><path fill="{a}" d="M0 0h{thread * 4}v{t}H0z"/>'
           f'<path fill="{d}" d="M0 {thread * 2}h{t}v{thread * 2}H0zM{thread * 7} 0h{thread}v{t}h-{thread}z"/>'
           f'<path fill="{a}" d="M{thread * 4} {thread * 8}h{thread * 8}v{thread}h-{thread * 8}z"/>'
           f'<path fill="none" stroke="#05061a" stroke-opacity=".16" d="{"".join(f"M{i * thread} 0v{t}M0 {i * thread}h{t}" for i in range(12))}"/></pattern></defs>']
    for i, line in enumerate(["Every chart", "needs a", "Legend."]):
        cut = i == 2
        edge = f'stroke="{theme["ink"]}" stroke-width="{size / 9:.1f}" stroke-linejoin="round" paint-order="stroke"'
        at = x + (size / 20 if cut else 0)
        if cut:
            out.append(write(line, at + 1, y + i * gap + 4, size, "#000", "big", extra=f'fill-opacity=".22" stroke="#000" stroke-opacity=".22" stroke-width="{size / 9:.1f}" stroke-linejoin="round"'))
        out.append(write(line, at, y + i * gap, size, "url(#madras)" if cut else theme["ink"], "big", extra=edge if cut else ""))
    return "".join(out)


def svg(w, h, label, body, left=0):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{left} 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
            f"<title>{label}</title>{body}</svg>\n")


def main():
    days = fetch()
    lead = (days[0][0].weekday() + 1) % 7  # weeks start on Sunday
    padded = [(None, None)] * lead + days
    weeks = [padded[i:i + 7] for i in range(0, len(padded), 7)][-53:]
    total = sum(n for week in weeks for _, n in week if n)
    best, most = max(days, key=lambda d: d[1])
    summary = f"{total} contributions in a year. Busiest day: {best.day} {best:%B}, with {most}."
    label = f"Every chart needs a Legend. Hi, I'm Dickson. A messy chart whose lines fall into a cloth woven from {summary}"
    IMAGES.mkdir(exist_ok=True)

    for name, theme in THEMES.items():
        random.seed(7)
        cx, cy = 23, 372
        body = fabric.defs(still=False) + css(7, cx, cx + 954, [cy + 30 * d + 15 for d in range(7)])
        body += title(theme, 21, 92, 76, 76)
        body += write("Hi, I\u2019m Dickson. I\u2019m the Legend.", 23, 296, 25, theme["ink"], "bold")
        body += write("Most AI guesses. Mine looks it up first.", 23, 326, 20, theme["soft"])
        landing = [cx + 18 * i + 9 for i in (50, 48, 46, 44)]
        body += mess(theme, (520, 40, 810, 300), landing, cy, 8)
        body += cloth(theme, weeks, cx, cy, (18, 30), 6, "a") + SHUTTLE
        body += tag(theme, 801, 22, 174)
        body += key(theme, 23, 660, 5, 196)
        body += write(summary, 23, 700, 17, theme["soft"])
        (IMAGES / f"cloth-wide-{name}.svg").write_text(svg(958, 712, label, body, 21))

        random.seed(7)
        body = fabric.defs(still=False) + css(14, 18, 382, [top + 21 * d + 10 for top in (560, 762) for d in range(7)])
        body += title(theme, 16, 56, 57, 58)
        body += write("Hi, I\u2019m Dickson. I\u2019m the Legend.", 18, 214, 22, theme["ink"], "bold")
        body += write("Most AI guesses. Mine looks it up first.", 18, 241, 18.5, theme["soft"])
        half = weeks[-52:]
        x = 18
        landing = [x + 14 * i + 7 for i in (24, 22, 20, 18)]
        body += mess(theme, (20, 280, 290, 480), landing, 560, 7)
        body += cloth(theme, half[:26], x, 560, (14, 21), 7, "a")
        body += cloth(theme, half[26:], x, 762, (14, 21), 7, "b", 7) + SHUTTLE
        body += tag(theme, 216, 262, 164)
        body += key(theme, 18, 982, 2, 190)
        body += write(f"{total} contributions in a year.", 18, 1082, 17, theme["soft"])
        body += write(f"Busiest day: {best.day} {best:%B}, with {most}.", 18, 1106, 17, theme["soft"])
        (IMAGES / f"cloth-tall-{name}.svg").write_text(svg(368, 1116, label, body, 16))
    print(summary)


if __name__ == "__main__":
    main()
