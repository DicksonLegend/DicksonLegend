"""Pull a thread: a sewn label for each role, and the patch that comes out with it.

Run: python loom/roles.py
"""
from lettering import wrap, write
from weave import IMAGES, svg

INK, GOLD, PAPER = "#1c1f4a", "#ffb400", "#ffffff"

ROLES = [
    dict(file="ai", name="An AI engineer", cloth="#3b46b8",
         line="Then you want AI that looks things up before it speaks.",
         tags=[("EduRAG", "Finds the answer in your PDFs, then quizzes you on it."),
               ("MedGateRAG", "Shows its source, or says \u201cI don\u2019t know\u201d."),
               ("AIRA", "Four agents look at one business risk from four sides.")],
         tools=["RAG", "LangChain", "FAISS", "Local LLMs", "FastAPI", "React"]),
    dict(file="ml", name="An ML engineer", cloth="#0b776b",
         line="Then you know training the model was the easy part.",
         tags=[("ModelDoctor AI+", "Diagnoses a model, scores its health and retrains it."),
               ("EduRAG", "Runs a 4-bit Mistral 7B on your own computer."),
               ("AWS certificate", "Developing Machine Learning Solutions.")],
         tools=["Scikit-learn", "TensorFlow", "MLflow", "Docker", "AWS", "Python"]),
    dict(file="analyst", name="A data or AI analyst", cloth="#c8244e",
         line="Then scroll up. You just read a year of my data.",
         tags=[("ModelMatch AI", "Compares 30 models on price and 8 benchmarks, then explains its pick in plain English."),
               ("This page", "Collects, cleans and draws its own data every night.")],
         tools=["SQL", "Python", "Pandas", "Power BI", "Tableau", "NumPy"]),
]


def label(name, cloth, ink, thread, wide, loose=False):
    """The clickable label. Its thread tugs now and then, asking to be pulled."""
    w, h = (800, 78) if wide else (340, 78)
    size = 28 if wide else 21
    if loose and not wide:
        size = 19
    right = w - (92 if wide else 42)
    end = w - 8
    curl = (f"M{right - 14} 39C{right + 12} 14 {right + 30} 66 {right + 50} 40S{end - 12} 22 {end} 46" if wide
            else f"M{right - 10} 39C{right + 8} 16 {right + 20} 62 {end} 42")
    style = ("<style>.pull{transform-origin:0 0;animation:tug 5s ease-in-out infinite}"
             "@keyframes tug{0%,78%,100%{transform:none}84%{transform:translateX(5px)}88%{transform:translateX(-2px)}93%{transform:translateX(4px)}}"
             "@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>")
    dash = "3 9" if loose else "8 5"
    body = (style + f'<rect x="2" y="6" width="{right}" height="66" rx="6" fill="{cloth}"/>'
            f'<rect x="9" y="13" width="{right - 14}" height="52" rx="2" fill="none" stroke="{ink}" stroke-opacity=".7" stroke-width="2" stroke-dasharray="{dash}"/>'
            + write(name, 28 if wide else 20, 48 if wide else 46, size, ink, "big")
            + f'<g class="pull"><path d="{curl}" fill="none" stroke="{thread}" stroke-width="5" stroke-linecap="round"/><circle cx="{end - 1}" cy="{46 if wide else 42}" r="6" fill="{thread}"/></g>'
            f'<circle cx="{right - 14}" cy="39" r="4.5" fill="{ink}"/>')
    return svg(w, h, f"{name}. Click to pull the thread.", body)


def pinked(x, y, w, h, tooth=10):
    """An edge cut with pinking shears."""
    nx, ny = round(w / tooth), round(h / tooth)
    a, b = w / nx / 2, h / ny / 2
    return (f"M{x} {y}" + f"l{a:.2f} -6l{a:.2f} 6" * nx + f"l6 {b:.2f}l-6 {b:.2f}" * ny
            + f"l-{a:.2f} 6l-{a:.2f} -6" * nx + f"l-6 -{b:.2f}l6 -{b:.2f}" * ny + "z")


def button(x, y, r=19):
    holes = "".join(f'<circle cx="{x + i * 5.5}" cy="{y + j * 5.5}" r="2.6"/>' for i in (-1, 1) for j in (-1, 1))
    return (f'<circle cx="{x}" cy="{y + 2.5}" r="{r}" fill="#05061a" fill-opacity=".35"/><circle cx="{x}" cy="{y}" r="{r}" fill="{GOLD}"/>'
            f'<circle cx="{x}" cy="{y}" r="{r - 5}" fill="none" stroke="#c77f00" stroke-width="2"/><g fill="{INK}">{holes}</g>'
            f'<path d="M{x - 5.5} {y - 5.5}l11 11M{x + 5.5} {y - 5.5}l-11 11" stroke="{INK}" stroke-width="2.2"/>')


def tag(x, y, w, h, name, text, cloth):
    """A paper swing tag, sewn on through its hole."""
    out = [f'<path d="M{x + 16} {y}H{x + w}V{y + h}H{x}V{y + 16}z" fill="{PAPER}"/>'
           f'<path d="M{x - 6} {y - 7}q12 2 {24} 24" fill="none" stroke="{GOLD}" stroke-width="3.4" stroke-linecap="round"/>'
           f'<circle cx="{x + 19}" cy="{y + 18}" r="5" fill="{cloth}"/>',
           write(name, x + 33, y + 26, 20, cloth, "bold")]
    for i, line in enumerate(wrap(text, 16.5, w - 30)):
        out.append(write(line, x + 16, y + 50 + i * 20, 16.5, INK))
    return "".join(out)


def patch(role, wide):
    cloth, n = role["cloth"], len(role["tags"])
    w = 800 if wide else 360
    size = 24 if wide else 23
    lines = wrap(role["line"], size, w - 88 if wide else w - 64, "big")
    top = 66 if wide else 58
    y = top + (len(lines) - 1) * 31 + 34
    out = []
    x0 = 42 if wide else 32
    for i, line in enumerate(lines):
        out.append(write(line, x0, top + i * 31, size, PAPER, "big"))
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
        out.append(button(round(bx, 1), by) + write(tool, bx, by + 38, 16, PAPER, "bold", "middle"))
    h = y + (len(role["tools"]) - 1) // across * 72 + 70
    weave = (f'<defs><pattern id="p" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M0 0h16v48H0zM0 0h48v16H0z" fill="#fff" fill-opacity=".055"/>'
             '<path d="M30 0h4v48h-4zM0 30h48v4H0z" fill="#05061a" fill-opacity=".13"/></pattern></defs>')
    edge = pinked(10, 10, w - 20, h - 20)
    frame = (weave + f'<path d="{edge}" fill="{cloth}"/><path d="{edge}" fill="url(#p)"/>'
             f'<rect x="20" y="20" width="{w - 40}" height="{h - 40}" rx="3" fill="none" stroke="{PAPER}" stroke-opacity=".65" stroke-width="2" stroke-dasharray="8 5"/>')
    spoken = " ".join(f"{a}: {b}" for a, b in role["tags"])
    return svg(w, h, f"{role['line']} {spoken} Tools: {', '.join(role['tools'])}.", frame + "".join(out))


def undone(wide):
    """The thread you were told not to pull. The patch unravels and the message was underneath all along."""
    w, rows, rh = (800 if wide else 360), 12, 15
    x, y, cw = 20, 16, w - 40
    h = y * 2 + rows * rh
    colours = ["#dc2f5b", "#dc2f5b", "#ffb400", "#3b46b8", "#3b46b8", "#0f9384"]
    beat = 9.0
    rules, cloth = [], []
    for i in range(rows):
        side = "0" if i % 2 else "100%"
        a = 12 + i * 3.4
        rules.append(f".u{i}{{transform-box:fill-box;transform-origin:{side} 0;animation:u{i} {beat}s linear infinite}}"
                     f"@keyframes u{i}{{0%,{a:.1f}%{{transform:none}}{a + 3.4:.1f}%,92%{{transform:scaleX(0)}}{93 + i * .4:.1f}%{{transform:scaleX(0)}}{95 + i * .4:.1f}%,100%{{transform:none}}}}")
        cloth.append(f'<g class="u{i}"><rect x="{x}" y="{y + i * rh}" width="{cw}" height="{rh}" fill="{colours[i % 6]}"/>'
                     f'<rect x="{x}" y="{y + i * rh}" width="{cw}" height="{rh}" fill="url(#t)"/></g>')
    size, big = (34, "I said don\u2019t pull it.") if wide else (25, "I said don\u2019t pull it.")
    small = ["Since you\u2019re here: there\u2019s a bug to watch and a cloth to stitch below."]
    if not wide:
        small = ["Since you\u2019re here: there\u2019s a bug", "to watch and a cloth to stitch below."]
    mid = h / 2
    note = write(big, w / 2, mid - (2 if wide else 12), size, INK, "big", "middle")
    for i, line in enumerate(small):
        note += write(line, w / 2, mid + (32 if wide else 18) + i * 22, 18, INK, "body", "middle")
    still = "".join(f".u{i}{{transform:scaleX(0)}}" for i in range(rows - 2))
    style = f"<style>{''.join(rules)}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}{still}}}</style>"
    texture = ('<defs><pattern id="t" width="20" height="15" patternUnits="userSpaceOnUse" patternTransform="translate(20 16)">'
               '<path d="M0 0h10v7.5H0zM10 7.5h10v7.5H10z" fill="#fff" fill-opacity=".2"/><path d="M0 0h20M0 7.5h20M0 0v15M10 0v15" stroke="#05061a" stroke-opacity=".22" stroke-width="1.4"/></pattern></defs>')
    body = (style + texture + f'<rect x="{x - 8}" y="{y - 8}" width="{cw + 16}" height="{rows * rh + 16}" rx="5" fill="#e3dfee"/>' + note + "".join(cloth))
    return svg(w, h, f"The patch comes undone. {big} {' '.join(small)}", body)


def main():
    for size, wide in (("wide", True), ("tall", False)):
        for role in ROLES:
            (IMAGES / f"role-{role['file']}-{size}.svg").write_text(label(role["name"], role["cloth"], PAPER, GOLD, wide))
            (IMAGES / f"patch-{role['file']}-{size}.svg").write_text(patch(role, wide))
        words = "Just looking? Please don\u2019t pull this" if wide else "Please don\u2019t pull this"
        (IMAGES / f"role-nobody-{size}.svg").write_text(label(words, "#e3dfee", INK, "#dc2f5b", wide, True))
        (IMAGES / f"patch-nobody-{size}.svg").write_text(undone(wide))


if __name__ == "__main__":
    main()
