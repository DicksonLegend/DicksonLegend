"""Sews the project labels, the toolbox swatches and the hem. Run: python loom/labels.py"""
import fabric
from fabric import CREAM, GOLD, GREEN, INDIGO, INK, THREAD, WINE
from lettering import width, wrap, write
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
    dict(file="medgaterag", cloth=WINE, ink=CREAM, pop=THREAD, art=GATE,
         ask="What if an AI doctor could say \u201cI\u00a0don\u2019t\u00a0know\u201d?", name="MedGateRAG",
         what="Answers medical questions on a laptop, with no internet. It shows its source, and refuses when it isn\u2019t sure.",
         made="Made of a local LLM, retrieval and healthy doubt"),
    dict(file="edurag", cloth=INDIGO, ink=CREAM, pop=THREAD, art=BOOK,
         ask="Can AI teach without the internet?", name="EduRAG",
         what="Feed it your PDFs. It answers from them, then quizzes you on them, all on your own computer.",
         made="Made of Mistral 7B, FAISS, FastAPI and React"),
    dict(file="modeldoctor", cloth=GREEN, ink=CREAM, pop=THREAD, art=HEART,
         ask="Who do sick models call?", name="ModelDoctor AI+",
         what="Finds what\u2019s wrong with an ML model, scores its health out of 100, then retrains it.",
         made="Made of FastAPI, MLflow, DVC, Docker and React"),
    dict(file="modelmatch", cloth=GOLD, ink=INK, pop="#8c1c3a", art=RING,
         ask="Which LLM should I\u00a0marry?", name="ModelMatch AI",
         what="Describe your project and it introduces you to the right one from 30 models and 11 providers.",
         made="Made of FastAPI, React and GPT-4o"),
]
SWATCHES = {"data": (INDIGO, GOLD), "models": (WINE, GOLD), "apps": (GREEN, INDIGO), "tools": (WINE, GREEN)}


def check(a, b, w, h, t, uid):
    """A small plain-weave check of two dyes, with rounded threads."""
    return (f'<defs><pattern id="a{uid}" width="{8 * t}" height="{8 * t}" patternUnits="userSpaceOnUse"><path fill="{a}" d="M0 0h{8 * t}v{8 * t}H0z"/><path fill="{b}" d="M0 0h{4 * t}v{8 * t}H0z"/></pattern>'
            f'<pattern id="b{uid}" width="{8 * t}" height="{8 * t}" patternUnits="userSpaceOnUse"><path fill="{a}" d="M0 0h{8 * t}v{8 * t}H0z"/><path fill="{b}" d="M0 0h{8 * t}v{4 * t}H0z"/></pattern>'
            f'<pattern id="c{uid}" width="{2 * t}" height="{2 * t}" patternUnits="userSpaceOnUse"><path fill="#fff" d="M0 0h{t}v{t}H0zM{t} {t}h{t}v{t}h-{t}z"/></pattern>'
            f'<pattern id="d{uid}" width="{2 * t}" height="{2 * t}" patternUnits="userSpaceOnUse"><path d="M0 {t * .35}h{t}M{t} {t * 1.35}h{t}M{t * 1.35} 0v{t}M{t * .35} {t}v{t}" stroke="#fff" stroke-opacity=".25" stroke-width="{t * .27:.2f}"/>'
            f'<path d="M0 {t * .93}h{t}M{t} {t * 1.93}h{t}M{t * 1.93} 0v{t}M{t * .93} {t}v{t}M0 0v{t}M{t} 0v{t}" stroke="#000" stroke-opacity=".26" stroke-width="{t * .17:.2f}"/></pattern>'
            f'<mask id="m{uid}"><rect width="{w}" height="{h}" fill="url(#c{uid})"/></mask></defs>'
            f'<rect width="{w}" height="{h}" fill="url(#a{uid})"/><rect width="{w}" height="{h}" fill="url(#b{uid})" mask="url(#m{uid})"/><rect width="{w}" height="{h}" fill="url(#d{uid})"/>')


def label(p):
    ink, r = p["ink"], fabric.rng(len(p["ask"]))
    out = [fabric.defs(), fabric.cloth(r, 5, 3, 410, 298, p["cloth"]), fabric.border(r, 5, 3, 410, 298, THREAD if ink == CREAM else "#3a3560")]
    spots = [(301 + i * 8 + 1.5, 32 + j * 8 + 1.5) for j, row in enumerate(p["art"]) for i, c in enumerate(row) if c == "#"]
    out.append(fabric.crosses(r, spots, 5, p["pop"]))
    y = 60
    for line in wrap(p["ask"], 29, 250, "head"):
        out.append(write(line, 34, y, 29, ink, "head"))
        y += 32
    out.append(write(p["name"], 34, 174, 21, THREAD if ink == CREAM else "#8c1c3a", "head"))
    for i, line in enumerate(wrap(p["what"], 17.5, 352)):
        out.append(write(line, 34, 199 + i * 21, 17.5, ink))
    out.append(write(p["made"], 34, 270, 15, THREAD if ink == CREAM else ink, "bold"))
    return svg(420, 314, f"{p['ask']} {p['name']}. {p['what']} {p['made']}.".replace("\u00a0", " "), "".join(out))


def quote(wide):
    """The dare. One bright band that works on light and dark pages."""
    lines = ["Hand me the chart nobody can read.", "I\u2019ll be the Legend."] if wide else ["Hand me the chart", "nobody can read.", "I\u2019ll be the Legend."]
    w, h, size, x, y, gap = (1000, 234, 47, 50, 92, 66) if wide else (368, 240, 32, 30, 74, 50)
    r, thread = fabric.rng(3), "#a3173f"
    body = fabric.defs() + fabric.cloth(r, 5, 3, w - 10, h - 17, GOLD) + fabric.border(r, 5, 3, w - 10, h - 17, "#2d2f63")
    for i, line in enumerate(lines):
        body += fabric.satin(line, x, y + i * gap, size, INK)
    end, base = x + width(lines[-1], size, "big"), y + (len(lines) - 1) * gap + size * .5
    body += fabric.run(r, x + 2, base, end, base, thread, 13, 6, 3.6)
    if wide:
        # A needle that has just finished underlining the last line.
        body += fabric.strand(f"M{end - 2:.1f} {base}c14 -7 24 7 38 1", thread, 2.6) + fabric.needle(end + 30, base + 1, -5)
    return svg(w, h, " ".join(lines), body)


def spool(name, colour, ink):
    """A reel of thread. Visitors click one to add a stitch."""
    turns = "".join(f"M13 {27 + i * 4.6:.1f}q47 7 94 0" for i in range(15))
    body = (fabric.defs() + '<defs><linearGradient id="round" x1="0" x2="1"><stop stop-opacity=".42"/><stop offset=".3" stop-color="#fff" stop-opacity=".22"/><stop offset=".6" stop-opacity="0"/><stop offset="1" stop-opacity=".45"/></linearGradient></defs>'
            f'<g filter="url(#lift)"><rect x="12" y="20" width="96" height="76" fill="{colour}"/></g>'
            f'<path d="{turns}" stroke="#000" stroke-opacity=".28" stroke-width="1.1" fill="none"/><path d="{turns}" transform="translate(0 1.5)" stroke="#fff" stroke-opacity=".2" stroke-width="1.1" fill="none"/>'
            '<path d="M12 20h96v76H12z" fill="url(#round)"/>'
            '<g filter="url(#drop)"><rect x="3" y="6" width="114" height="18" rx="6" fill="url(#wood)"/><rect x="3" y="92" width="114" height="18" rx="6" fill="url(#wood)"/></g>'
            '<path d="M10 9.500h100M10 95.500h100" stroke="#fff" stroke-opacity=".3" stroke-width="1.4" stroke-linecap="round"/>'
            + write(name, 60, 65, 21, ink, "head", "middle"))
    return svg(120, 118, f"A spool of {name.lower()} thread", body)


def main():
    (IMAGES / "quote-wide.svg").write_text(quote(True))
    (IMAGES / "quote-tall.svg").write_text(quote(False))
    for name, colour, ink in [("Indigo", INDIGO, CREAM), ("Leaf", GREEN, CREAM),
                              ("Madder", "#b3204b", CREAM), ("Turmeric", GOLD, INK)]:
        (IMAGES / f"spool-{name.lower()}.svg").write_text(spool(name, colour, ink))
    for p in PROJECTS:
        (IMAGES / f"label-{p['file']}.svg").write_text(label(p))
    for name, (a, b) in SWATCHES.items():
        (IMAGES / f"swatch-{name}.svg").write_text(svg(48, 48, f"{name} swatch", check(a, b, 48, 48, 4, name)))
    (IMAGES / "hem.svg").write_text(svg(1000, 20, "The hem of the cloth", check(WINE, GOLD, 1000, 20, 5, "hem")))


if __name__ == "__main__":
    main()
