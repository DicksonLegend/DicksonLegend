"""Pull a thread: a sewn label for each role, and the patch that comes out with it.

Run: python loom/roles.py
"""
import fabric
from fabric import CREAM, GOLD, GREEN, INDIGO, INK, LINEN, THREAD, WINE
from lettering import wrap, write
from weave import IMAGES, svg

ROLES = [
    dict(file="ai", name="An AI engineer", cloth=INDIGO,
         line="Then you want AI that looks things up before it speaks.",
         tags=[("EduRAG", "Finds the answer in your PDFs, then quizzes you on it."),
               ("MedGateRAG", "Shows its source, or says \u201cI\u00a0don\u2019t\u00a0know\u201d."),
               ("AIRA", "Four agents look at one business risk from four sides.")],
         tools=["RAG", "LangChain", "FAISS", "Local LLMs", "FastAPI", "React"]),
    dict(file="ml", name="An ML engineer", cloth=GREEN,
         line="Then you know training the model was the easy part.",
         tags=[("ModelDoctor AI+", "Diagnoses a model, scores its health and retrains it."),
               ("EduRAG", "Runs a 4-bit Mistral 7B on your own computer."),
               ("AWS certificate", "Developing Machine Learning Solutions.")],
         tools=["Scikit-learn", "TensorFlow", "MLflow", "Docker", "AWS", "Python"]),
    dict(file="analyst", name="A data or AI analyst", cloth=WINE,
         line="Then scroll up. You just read a year of my data.",
         tags=[("ModelMatch AI", "Compares 30 models on price and 8 benchmarks, then explains its pick in plain English."),
               ("This page", "Collects, cleans and draws its own data every night.")],
         tools=["SQL", "Python", "Pandas", "Power BI", "Tableau", "NumPy"]),
]


def label(name, cloth, ink, thread, wide, loose=False):
    """The clickable label. Its thread tugs now and then, asking to be pulled."""
    w, h = (800, 82) if wide else (340, 82)
    size = 29 if wide else 23
    r = fabric.rng(len(name))
    right, end = w - (92 if wide else 42), w - 8
    a, y = right - 12, 38
    bend = (((a, y), (a + 26, 13), (a + 44, 65), (a + 64, 39)), ((a + 64, 39), (a + 82, 14), (end - 16, 18), (end, 46))) if wide else (((a, y), (a + 16, 14), (a + 28, 62), (end, 42)),)
    points = [q for p in bend for q in fabric.curve(*p)]
    curl = "M{} {}".format(*points[0]) + "".join("C{} {} {} {} {} {}".format(*(v for q in p[1:] for v in q)) for p in bend)
    spun = fabric.twist(points, 5)
    style = ("<style>.pull{animation:tug 5s ease-in-out infinite}"
             "@keyframes tug{0%,78%,100%{transform:none}84%{transform:translateX(5px)}88%{transform:translateX(-2px)}93%{transform:translateX(4px)}}"
             "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    ty = points[-1][1]
    body = (style + fabric.defs(still=False) + fabric.cloth(r, 3, 3, right, 68, cloth, still=False, hem=0)
            + fabric.border(r, 3, 3, right, 68, "#8f8aa8" if loose else thread, 7, **(dict(long=3, gap=8) if loose else {}))
            + write(name, 30 if wide else 22, 47 if wide else 45, size, ink, "head")
            + f'<circle cx="{a}" cy="{y}" r="6.500" fill="#000" fill-opacity=".45"/><circle cx="{a}" cy="{y}" r="6.500" fill="none" stroke="url(#steel)" stroke-width="2.4"/>'
            f'<g class="pull">{fabric.strand(curl, thread, 5)}<path d="{spun}" stroke="#000" stroke-opacity=".25" stroke-width="1"/>'
            + fabric.strand(f"M{end} {ty}l-5 12M{end} {ty}l0 13M{end} {ty}l5 11", thread, 2)
            + f'<circle cx="{end}" cy="{ty}" r="5.500" fill="{thread}"/><circle cx="{end - 1.5}" cy="{ty - 1.8}" r="1.8" fill="#fff" fill-opacity=".5"/></g>')
    return svg(w, h, f"{name}. Click to pull the thread.", body)


def pinked(x, y, w, h, tooth=10):
    """An edge cut with pinking shears."""
    nx, ny = round(w / tooth), round(h / tooth)
    a, b = w / nx / 2, h / ny / 2
    return (f"M{x} {y}" + f"l{a:.2f} -6l{a:.2f} 6" * nx + f"l6 {b:.2f}l-6 {b:.2f}" * ny
            + f"l-{a:.2f} 6l-{a:.2f} -6" * nx + f"l-6 -{b:.2f}l6 -{b:.2f}" * ny + "z")


def button(x, y, r=19):
    holes = "".join(f'<circle cx="{x + i * 5.2:.1f}" cy="{y + j * 5.2:.1f}" r="2.7"/>' for i in (-1, 1) for j in (-1, 1))
    return (f'<g filter="url(#drop)"><circle cx="{x}" cy="{y}" r="{r}" fill="url(#dome)"/></g><circle cx="{x}" cy="{y}" r="{r - 4.5}" fill="#000" fill-opacity=".07" stroke="#8a5a10" stroke-opacity=".55" stroke-width="1.2"/>'
            f'<circle cx="{x}" cy="{y + .9}" r="{r - 4.5}" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width=".9"/><g fill="#3b2408">{holes}</g>'
            + fabric.strand(f"M{x - 5.2:.1f} {y - 5.2:.1f}l10.4 10.4", "#2d2f63", 2, .2) + fabric.strand(f"M{x + 5.2:.1f} {y - 5.2:.1f}l-10.4 10.4", "#3a3d78", 2))


def tag(x, y, w, h, name, text, cloth):
    """A card swing tag, tied on through its eyelet."""
    out = [f'<g filter="url(#drop)"><path d="M{x + 17} {y}H{x + w - 2}q2 0 2 2V{y + h - 2}q0 2 -2 2H{x + 2}q-2 0 -2 -2V{y + 17}z" fill="#fdf8ef"/></g>'
           f'<path d="M{x + 19} {y + 4}H{x + w - 4}V{y + h - 4}H{x + 4}V{y + 19}z" fill="none" stroke="{cloth}" stroke-opacity=".22"/>'
           f'<circle cx="{x + 20}" cy="{y + 19}" r="5" fill="{cloth}"/><circle cx="{x + 20}" cy="{y + 19}" r="5.5" fill="none" stroke="#b98a2e" stroke-width="2"/>',
           fabric.strand(f"M{x - 7} {y - 8}q14 3 {27} 27", THREAD, 2.6),
           write(name, x + 34, y + 26, 20, cloth, "head")]
    for i, line in enumerate(wrap(text, 16.5, w - 30)):
        out.append(write(line, x + 16, y + 50 + i * 20, 16.5, INK))
    return "".join(out)


def patch(role, wide):
    cloth, n = role["cloth"], len(role["tags"])
    w = 800 if wide else 360
    size = 28 if wide else 24
    lines = wrap(role["line"], size, w - 88 if wide else w - 64, "head")
    top = 66 if wide else 58
    y = top + (len(lines) - 1) * 31 + 34
    out = []
    x0 = 42 if wide else 32
    for i, line in enumerate(lines):
        out.append(write(line, x0, top + i * 31, size, CREAM, "head"))
    if wide:
        gap = 18
        tw = (w - 2 * x0 - gap * (n - 1)) / n
        th = 50 + 20 * max(len(wrap(t, 16.5, tw - 30)) for _, t in role["tags"])
        for i, (name, text) in enumerate(role["tags"]):
            out.append(tag(x0 + i * (tw + gap), y, tw, th, name, text, cloth))
        y += th + 42
        across, step, left = 6, (w - 2 * x0) / 6, x0
    else:
        tw = w - 2 * x0
        for name, text in role["tags"]:
            th = 50 + 20 * len(wrap(text, 16.5, tw - 30))
            out.append(tag(x0, y, tw, th, name, text, cloth))
            y += th + 20
        y += 20
        across, step, left = 3, tw / 3, x0
    for i, tool in enumerate(role["tools"]):
        bx, by = left + step * (i % across + .5), y + i // across * 72
        out.append(button(round(bx, 1), by) + write(tool, bx, by + 39, 16, CREAM, "bold", "middle"))
    h = y + (len(role["tools"]) - 1) // across * 72 + 78
    r = fabric.rng(len(role["line"]))
    edge = pinked(8, 8, w - 16, h - 22)
    frame = fabric.defs() + fabric.cloth(r, 8, 8, w - 16, h - 22, cloth, path=edge, hem=0) + fabric.border(r, 8, 8, w - 16, h - 22, THREAD, 12)
    spoken = " ".join(f"{a}: {b}" for a, b in role["tags"]).replace("\u00a0", " ")
    return svg(w, h, f"{role['line']} {spoken} Tools: {', '.join(role['tools'])}.", frame + "".join(out))


def undone(wide):
    """The thread you were told not to pull. The patch unravels and the message was underneath all along."""
    w, rows, rh = (800 if wide else 360), 12, 15
    x, y, cw = 20, 16, w - 40
    h = y * 2 + rows * rh
    colours = [WINE, WINE, GOLD, INDIGO, INDIGO, GREEN]
    beat = 9.0
    rules, cloth = [], []
    for i in range(rows):
        side = "0" if i % 2 else "100%"
        a = 12 + i * 3.4
        rules.append(f".u{i}{{transform-box:fill-box;transform-origin:{side} 0;animation:u{i} {beat}s linear infinite}}"
                     f"@keyframes u{i}{{0%,{a:.1f}%{{transform:none}}{a + 3.4:.1f}%,92%{{transform:scaleX(0)}}{93 + i * .4:.1f}%{{transform:scaleX(0)}}{95 + i * .4:.1f}%,100%{{transform:none}}}}")
        cloth.append(f'<g class="u{i}"><rect x="{x}" y="{y + i * rh}" width="{cw}" height="{rh}" fill="{colours[i % 6]}"/>'
                     f'<rect x="{x}" y="{y + i * rh}" width="{cw}" height="{rh}" fill="url(#t)"/></g>')
    size, big = (38, "I said don\u2019t pull it.") if wide else (28, "I said don\u2019t pull it.")
    small = ["Since you\u2019re here: there\u2019s a bug to watch and a cloth to stitch below."]
    if not wide:
        small = ["Since you\u2019re here: there\u2019s a bug", "to watch and a cloth to stitch below."]
    mid = h / 2
    note = write(big, w / 2, mid - (2 if wide else 12), size, INK, "head", "middle")
    for i, line in enumerate(small):
        note += write(line, w / 2, mid + (32 if wide else 18) + i * 22, 18, INK, "body", "middle")
    still = "".join(f".u{i}{{transform:scaleX(0)}}" for i in range(rows - 2))
    style = f"<style>{''.join(rules)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}{still}}}</style>"
    texture = ('<defs><pattern id="t" width="15" height="15" patternUnits="userSpaceOnUse" patternTransform="translate(20 16)">'
               '<path d="M0 2.5h7.500M7.500 10h7.500M10 0v7.500M2.5 7.500v7.500" stroke="#fff" stroke-opacity=".24" stroke-width="2.1"/>'
               '<path d="M0 7h7.500M7.500 14.500h7.500M14.500 0v7.500M7 7.500v7.500M.5 0v7.500M8 0v7.500M8 7.500v7.500M.5 7.500v7.500" stroke="#05061a" stroke-opacity=".26" stroke-width="1.2"/></pattern></defs>')
    r = fabric.rng(8)
    body = (style + fabric.defs(still=False) + texture + fabric.cloth(r, x - 10, y - 10, cw + 20, rows * rh + 20, LINEN, still=False, hem=0) + note + "".join(cloth))
    return svg(w, h, f"The patch comes undone. {big} {' '.join(small)}", body)


def main():
    for size, wide in (("wide", True), ("tall", False)):
        for role in ROLES:
            (IMAGES / f"role-{role['file']}-{size}.svg").write_text(label(role["name"], role["cloth"], CREAM, THREAD, wide))
            (IMAGES / f"patch-{role['file']}-{size}.svg").write_text(patch(role, wide))
        words = "Just looking? Please don\u2019t pull this" if wide else "Please don\u2019t pull this"
        (IMAGES / f"role-nobody-{size}.svg").write_text(label(words, LINEN, INK, "#b3204b", wide, True))
        (IMAGES / f"patch-nobody-{size}.svg").write_text(undone(wide))


if __name__ == "__main__":
    main()
