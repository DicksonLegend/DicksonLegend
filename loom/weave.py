"""Weaves the profile picture: a messy chart whose lines fall into a cloth of real contributions.

Lengthwise threads are weeks, crosswise threads are days. Run: python loom/weave.py
"""
import pathlib
import random

from lettering import write
from threads import fetch

IMAGES = pathlib.Path(__file__).parent.parent / "images"

# Madras check colours: indigo, leaf, madder, turmeric.
THEMES = {
    "light": dict(steel="#c9cfe6", ink="#1c1f4a", soft="#5a5d80", bare="#e3dfee", warp0="#d3cee4",
                  dye=["#3b46b8", "#0f9384", "#dc2f5b", "#ffb400"], tag="#1c1f4a", tagink="#ffffff", shade=.20),
    "dark": dict(steel="#dfe4ff", ink="#f4f1ff", soft="#a9a8cc", bare="#25284f", warp0="#1b1e40",
                 dye=["#5f6cf0", "#14b8a0", "#ff4d78", "#ffc21f"], tag="#f4f1ff", tagink="#1c1f4a", shade=.30),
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


SHUTTLE = ('<g class="shuttle"><path d="M-34 0Q-16 -13 6 -12T34 0Q16 13 -6 12T-34 0z" fill="#8a4b2a" stroke="#5d2f18" stroke-width="2"/>'
           '<rect x="-13" y="-6" width="26" height="12" rx="5" fill="#ffb400"/><path d="M-7 -6v12M-1 -6v12M5 -6v12" stroke="#c77f00" stroke-width="2"/></g>')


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
           # Thin shadows on each crossing make the threads look round.
           f'<pattern id="s{uid}" width="{2 * thread}" height="{2 * thread}" patternUnits="userSpaceOnUse" patternTransform="translate({x} {y})">'
           f'<path stroke="#05061a" stroke-opacity="{theme["shade"]}" stroke-width="{thread * .22:.2f}" '
           f'd="M0 0h{thread}M0 {thread}h{thread}M{thread} {thread}h{thread}M{thread} {2 * thread}h{thread}'
           f'M{thread} 0v{thread}M{2 * thread} 0v{thread}M0 {thread}v{thread}M{thread} {thread}v{thread}"/></pattern></defs>']
    out.append('<g class="warp">')
    for i, week in enumerate(weeks):
        colour = dye(theme, sum(n for _, n in week if n), WEEK_STEPS, "warp0")
        out.append(f'<rect x="{x + i * cw}" y="{y - thread}" width="{cw}" height="{h + thread}" fill="{colour}"/>')
        knots = "".join(
            f"M{x + i * cw + (k + .5) * thread:.1f} {y + h}q{random.uniform(-2, 2):.1f} 7 {random.uniform(-2.5, 2.5):.1f} {random.uniform(11, 17):.1f}"
            for k in range(round(cw / thread)))
        out.append(f'<path d="{knots}" stroke="{colour}" stroke-width="{thread * .55:.1f}" stroke-linecap="round" fill="none"/>')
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
        d += f"C{ex + 46} {ey - 26:.0f} {tx} {ey + 10:.0f} {tx} {y_cloth - 56}V{y_cloth}"
        out.append(f'<path class="line" pathLength="1" style="animation-delay:{k * .16:.2f}s" d="{d}" fill="none" '
                   f'stroke="{theme["dye"][k]}" stroke-width="{thick}" stroke-linecap="round" stroke-linejoin="round"/>'
                   f'<path class="twist" d="{d}" fill="none" stroke="#fff" stroke-opacity=".38" stroke-width="{thick * .5}" stroke-dasharray="2.5 6"/>')
    return "".join(out)


def tag(theme, x, y, w):
    """The legend itself, sewn on like a clothing label."""
    h = 132
    out = [f'<g class="tag"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="5" fill="{theme["tag"]}"/>'
           f'<rect x="{x + 6}" y="{y + 6}" width="{w - 12}" height="{h - 12}" rx="2" fill="none" stroke="{theme["tagink"]}" stroke-opacity=".55" stroke-width="1.6" stroke-dasharray="6 4"/>']
    for k, name in enumerate(reversed(LINES)):
        yy = y + 31 + k * 25
        out.append(f'<path d="M{x + 18} {yy}q7 -9 14 0t14 0" fill="none" stroke="{theme["dye"][3 - k]}" stroke-width="5" stroke-linecap="round"/>')
        out.append(write(name, x + 56, yy + 6, 18, theme["tagink"], "bold"))
    return "".join(out) + "</g>"


def key(theme, x, y, columns, step):
    out = []
    for i, mood in enumerate(MOODS):
        cx, cy = x + (i % columns) * step, y + (i // columns) * 32
        fill = theme["dye"][i - 1] if i else theme["bare"]
        out.append(f'<rect x="{cx}" y="{cy - 16}" width="22" height="22" rx="3" fill="{fill}"/>'
                   f'<path d="M{cx} {cy - 8.7}h22M{cx} {cy - 1.3}h22M{cx + 7.3} {cy - 16}v22M{cx + 14.7} {cy - 16}v22" stroke="#05061a" stroke-opacity="{theme["shade"]}" stroke-width="1.2"/>')
        out.append(write(mood, cx + 31, cy + 1, 17, theme["ink"], "bold"))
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
           f'<path fill="none" stroke="#05061a" stroke-opacity=".22" d="{"".join(f"M{i * thread} 0v{t}M0 {i * thread}h{t}" for i in range(12))}"/></pattern></defs>']
    for i, line in enumerate(["Every chart", "needs a", "Legend."]):
        cut = i == 2
        edge = f'stroke="{theme["ink"]}" stroke-width="{size / 9:.1f}" stroke-linejoin="round" paint-order="stroke"'
        out.append(write(line, x + (size / 20 if cut else 0), y + i * gap, size, "url(#madras)" if cut else theme["ink"], "big",
                         extra=edge if cut else ""))
    return "".join(out)


def svg(w, h, label, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{label}">'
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
        body = css(7, cx, cx + 954, [cy + 30 * d + 15 for d in range(7)])
        body += title(theme, 20, 92, 76, 76)
        body += write("Hi, I'm Dickson. I'm the Legend.", 22, 296, 25, theme["ink"], "bold")
        body += write("Most AI guesses. Mine looks it up first.", 22, 326, 21, theme["soft"])
        landing = [cx + 18 * i + 9 for i in (50, 48, 46, 44)]
        body += mess(theme, (520, 40, 810, 300), landing, cy, 8)
        body += cloth(theme, weeks, cx, cy, (18, 30), 6, "a") + SHUTTLE
        body += tag(theme, 800, 22, 176)
        body += key(theme, 23, 660, 5, 196)
        body += write(summary, 23, 700, 17, theme["soft"])
        (IMAGES / f"cloth-wide-{name}.svg").write_text(svg(1000, 716, label, body))

        random.seed(7)
        body = css(14, 18, 382, [top + 21 * d + 10 for top in (560, 762) for d in range(7)])
        body += title(theme, 10, 56, 58, 58)
        body += write("Hi, I'm Dickson. I'm the Legend.", 12, 214, 22, theme["ink"], "bold")
        body += write("Most AI guesses. Mine looks it up first.", 12, 241, 19, theme["soft"])
        half = weeks[-52:]
        x = 18
        landing = [x + 14 * i + 7 for i in (24, 22, 20, 18)]
        body += mess(theme, (20, 280, 290, 480), landing, 560, 7)
        body += cloth(theme, half[:26], x, 560, (14, 21), 7, "a")
        body += cloth(theme, half[26:], x, 762, (14, 21), 7, "b", 7) + SHUTTLE
        body += tag(theme, 222, 262, 166)
        body += key(theme, 18, 982, 2, 190)
        body += write(f"{total} contributions in a year.", 18, 1082, 17, theme["soft"])
        body += write(f"Busiest day: {best.day} {best:%B}, with {most}.", 18, 1106, 17, theme["soft"])
        (IMAGES / f"cloth-tall-{name}.svg").write_text(svg(400, 1120, label, body))
    print(summary)


if __name__ == "__main__":
    main()
