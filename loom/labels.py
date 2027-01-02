"""Sews the project labels, the toolbox swatches and the hem. Run: python loom/labels.py"""
from lettering import wrap, write
from weave import IMAGES, svg

# Cross-stitch pictures, one character per stitch.
GATE = ["..#######..", ".#.......#.", "#...###...#", "#..#...#..#", "#......#..#", "#.....#...#",
        "#....#....#", "#.........#", "#....#....#", ".#.......#.", "..#######.."]
BOOK = ["...........", ".####.####.", "#....#....#", "#.##.#.##.#", "#....#....#", "#.##.#.##.#",
        "#....#....#", "#.##.#.##.#", "#....#....#", "#####.#####", "....###...."]
HEART = ["..##...##..", ".#..#.#..#.", "#....#....#", "#...#.....#", "#...##....#", "####.#.####",
         ".#...##..#.", "..#...#.#..", "...#...#...", "....#.#....", ".....#....."]
RING = ["...#####...", "..#.#.#.#..", "...#.#.#...", "....#.#....", "...#####...", "..#.....#..",
        ".#.......#.", ".#.......#.", ".#.......#.", "..#.....#..", "...#####..."]

PROJECTS = [
    dict(file="medgaterag", cloth="#c8244e", ink="#ffffff", pop="#ffd257", art=GATE,
         ask="What if an AI doctor could say \u201cI don\u2019t know\u201d?", name="MedGateRAG",
         what="Answers medical questions on a laptop, with no internet. It shows its source, and refuses when it isn\u2019t sure.",
         made="Made of a local LLM, retrieval and healthy doubt"),
    dict(file="edurag", cloth="#3b46b8", ink="#ffffff", pop="#ffd257", art=BOOK,
         ask="Can AI teach without the internet?", name="EduRAG",
         what="Feed it your PDFs. It answers from them, then quizzes you on them, all on your own computer.",
         made="Made of Mistral 7B, FAISS, FastAPI and React"),
    dict(file="modeldoctor", cloth="#0b776b", ink="#ffffff", pop="#ffd257", art=HEART,
         ask="Who do sick models call?", name="ModelDoctor AI+",
         what="Finds what\u2019s wrong with an ML model, scores its health out of 100, then retrains it.",
         made="Made of FastAPI, MLflow, DVC, Docker and React"),
    dict(file="modelmatch", cloth="#ffb400", ink="#1c1f4a", pop="#c8244e", art=RING,
         ask="Which LLM should I marry?", name="ModelMatch AI",
         what="Describe your project and it introduces you to the right one from 30 models and 11 providers.",
         made="Made of FastAPI, React and GPT-4o"),
]
SWATCHES = {
    "data": ("#3b46b8", "#ffb400"), "models": ("#dc2f5b", "#ffb400"),
    "apps": ("#0f9384", "#3b46b8"), "tools": ("#dc2f5b", "#0f9384"),
}


def stitches(art, x, y, size, colour):
    d = "".join(f"M{x + i * size + 1.3:.1f} {y + j * size + 1.3:.1f}l{size - 2.6:.1f} {size - 2.6:.1f}m0 {2.6 - size:.1f}l{2.6 - size:.1f} {size - 2.6:.1f}"
                for j, row in enumerate(art) for i, c in enumerate(row) if c == "#")
    return f'<path d="{d}" stroke="{colour}" stroke-width="2.7" stroke-linecap="round" fill="none"/>'


def check(a, b, w, h, t, uid):
    """A small plain-weave check of two dyes."""
    band = f"M0 0h{4 * t}v{8 * t}H0z"
    return (f'<defs><pattern id="a{uid}" width="{8 * t}" height="{8 * t}" patternUnits="userSpaceOnUse"><path fill="{a}" d="M0 0h{8 * t}v{8 * t}H0z"/><path fill="{b}" d="{band}"/></pattern>'
            f'<pattern id="b{uid}" width="{8 * t}" height="{8 * t}" patternUnits="userSpaceOnUse"><path fill="{a}" d="M0 0h{8 * t}v{8 * t}H0z"/><path fill="{b}" d="M0 0h{8 * t}v{4 * t}H0z"/></pattern>'
            f'<pattern id="c{uid}" width="{2 * t}" height="{2 * t}" patternUnits="userSpaceOnUse"><path fill="#fff" d="M0 0h{t}v{t}H0zM{t} {t}h{t}v{t}h-{t}z"/></pattern>'
            f'<mask id="m{uid}"><rect width="{w}" height="{h}" fill="url(#c{uid})"/></mask></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#a{uid})"/><rect width="{w}" height="{h}" fill="url(#b{uid})" mask="url(#m{uid})"/>')


def label(p):
    ink = p["ink"]
    out = [f'<rect width="400" height="276" rx="7" fill="{p["cloth"]}"/>'
           f'<rect x="8" y="8" width="384" height="260" rx="3" fill="none" stroke="{ink}" stroke-opacity=".7" stroke-width="2" stroke-dasharray="8 5"/>',
           stitches(p["art"], 290, 26, 8, p["pop"])]
    y = 52
    for line in wrap(p["ask"], 27, 258, "big"):
        out.append(write(line, 24, y, 27, ink, "big"))
        y += 31
    out.append(write(p["name"], 24, 160, 21, p["pop"] if ink == "#ffffff" else ink, "bold"))
    for i, line in enumerate(wrap(p["what"], 17, 352)):
        out.append(write(line, 24, 184 + i * 20, 17, ink))
    out.append(write(p["made"], 24, 253, 15, ink, "bold"))
    return svg(400, 276, f"{p['ask']} {p['name']}. {p['what']} {p['made']}.", "".join(out))


def main():
    for p in PROJECTS:
        (IMAGES / f"label-{p['file']}.svg").write_text(label(p))
    for name, (a, b) in SWATCHES.items():
        (IMAGES / f"swatch-{name}.svg").write_text(svg(48, 48, f"{name} swatch", check(a, b, 48, 48, 4, name)))
    (IMAGES / "hem.svg").write_text(svg(1000, 20, "The hem of the cloth", check("#dc2f5b", "#ffb400", 1000, 20, 5, "hem")))


if __name__ == "__main__":
    main()
