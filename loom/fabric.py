"""The finish every piece shares: cloth, folded hems, stitches, embroidery and yarn.

Moving pictures use the light version of the cloth, because filters are slow to redraw.
"""
import math
import random

from lettering import write

# Deep dyes for whole pieces of cloth, and the threads that go with them.
INDIGO, GREEN, WINE, GOLD = "#3140a6", "#0d6f5d", "#9a1c46", "#efb137"
INK, CREAM, THREAD, LINEN = "#12142f", "#fbf5ee", "#f5c667", "#e9e4ee"


def rng(seed):
    return random.Random(seed)


def defs(still=True):
    out = ('<pattern id="weave" width="4" height="4" patternUnits="userSpaceOnUse"><path d="M0 0h2v2H0zM2 2h2v2H2z" fill="#fff" fill-opacity=".06"/>'
           '<path d="M0 2h2M2 4h2M2 0v2M4 2v2" stroke="#000" stroke-opacity=".1" stroke-width=".7"/></pattern>'
           '<linearGradient id="light" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#fff" stop-opacity=".14"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".17"/></linearGradient>'
           '<linearGradient id="steel" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#8b90a3"/><stop offset=".3" stop-color="#fff"/><stop offset=".6" stop-color="#c3c7d4"/><stop offset="1" stop-color="#6d7288"/></linearGradient>'
           '<linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#d9a06b"/><stop offset=".45" stop-color="#b87a47"/><stop offset="1" stop-color="#7c4a27"/></linearGradient>'
           '<radialGradient id="dome" cx=".35" cy=".3" r=".9"><stop stop-color="#ffe3a3"/><stop offset=".5" stop-color="#eeb13c"/><stop offset="1" stop-color="#b87a17"/></radialGradient>'
           '<pattern id="satin" width="3" height="3" patternUnits="userSpaceOnUse" patternTransform="rotate(68)"><path d="M0 .6h3" stroke="#fff" stroke-opacity=".14" stroke-width="1"/><path d="M0 2.3h3" stroke="#000" stroke-opacity=".26" stroke-width=".8"/></pattern>')
    if still:
        def slub(name, seeds, tone, k, cut):
            return (f'<filter id="{name}" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">'
                    f'<feTurbulence type="fractalNoise" baseFrequency=".8 .02" numOctaves="2" seed="{seeds[0]}" result="v"/>'
                    f'<feTurbulence type="fractalNoise" baseFrequency=".02 .8" numOctaves="2" seed="{seeds[1]}" result="u"/>'
                    f'<feComposite in="v" in2="u" operator="arithmetic" k2=".5" k3=".5"/>'
                    f'<feColorMatrix values="0 0 0 0 {tone}  0 0 0 0 {tone}  0 0 0 0 {tone}  {k} 0 0 0 {cut}"/></filter>')
        out += ('<filter id="lift" x="-6%" y="-10%" width="112%" height="128%"><feDropShadow dx="0" dy="1.2" stdDeviation="1" flood-color="#000" flood-opacity=".32"/>'
                '<feDropShadow dx="0" dy="4" stdDeviation="4.5" flood-color="#000" flood-opacity=".24"/></filter>'
                '<filter id="drop" x="-10%" y="-20%" width="120%" height="150%"><feDropShadow dx=".4" dy="1.8" stdDeviation="1.5" flood-color="#000" flood-opacity=".4"/></filter>'
                + slub("slub", (4, 9), 0, 2.6, -1.05) + slub("sheen", (21, 33), 1, 2.4, -1.05) +
                '<filter id="raise" x="-3%" y="-15%" width="106%" height="135%" color-interpolation-filters="sRGB"><feGaussianBlur in="SourceAlpha" stdDeviation=".8" result="b"/>'
                '<feSpecularLighting in="b" surfaceScale="1.3" specularConstant=".3" specularExponent="9" lighting-color="#fff" result="s"><feDistantLight azimuth="235" elevation="42"/></feSpecularLighting>'
                '<feComposite in="s" in2="SourceAlpha" operator="in" result="s"/><feMerge result="m"><feMergeNode in="SourceGraphic"/><feMergeNode in="s"/></feMerge>'
                '<feDropShadow in="m" dx=".4" dy="1.1" stdDeviation=".6" flood-color="#000" flood-opacity=".4"/></filter>')
    return f"<defs>{out}</defs>"


def slubs(r, x, y, w, h):
    """Slightly thicker threads here and there, drawn as plain lines."""
    dark = pale = ""
    for i in range(int((w + h) / 7)):
        if r.random() < w / (w + h):
            long = r.uniform(.12, .5) * w
            d = f"M{r.uniform(x, x + w - long):.0f} {round(r.uniform(y + 2, y + h - 2))}h{long:.0f}"
        else:
            long = r.uniform(.25, .9) * h
            d = f"M{round(r.uniform(x + 2, x + w - 2))} {r.uniform(y, y + h - long):.0f}v{long:.0f}"
        if i % 2:
            dark += d
        else:
            pale += d
    return (f'<path d="{dark}" stroke="#000" stroke-opacity=".04" stroke-width="1.3"/>'
            f'<path d="{pale}" stroke="#fff" stroke-opacity=".055" stroke-width="1.3"/>')


def cloth(r, x, y, w, h, colour, still=True, path=None, hem=14):
    """A piece of cloth with a folded edge and a soft shadow."""
    def shape(extra, dy=0):
        if path:
            return f'<path d="{path}" {extra}' + (f' transform="translate(0 {dy})"' if dy else "") + "/>"
        return f'<rect x="{x}" y="{y + dy}" width="{w}" height="{h}" rx="2.5" {extra}/>'

    if still:
        out = [shape(f'fill="{colour}" filter="url(#lift)"'), shape('fill="url(#weave)"'),
               shape('filter="url(#slub)" opacity=".12"') if not path else slubs(r, x, y, w, h),
               shape('filter="url(#sheen)" opacity=".1"') if not path else ""]
    else:
        out = [shape('fill="#000" fill-opacity=".09"', 5), shape('fill="#000" fill-opacity=".14"', 3), shape('fill="#000" fill-opacity=".22"', 1.4),
               shape(f'fill="{colour}"'), shape('fill="url(#weave)"'), slubs(r, x, y, w, h)]
    out.append(shape('fill="url(#light)"'))
    if hem:
        out.append(f'<rect x="{x + hem}" y="{y + hem}" width="{w - 2 * hem}" height="{h - 2 * hem}" fill="none" stroke="#000" stroke-opacity=".24" stroke-width="1.5"/>'
                   f'<rect x="{x + hem + 1.3}" y="{y + hem + 1.3}" width="{w - 2 * hem - 2.6}" height="{h - 2 * hem - 2.6}" fill="none" stroke="#fff" stroke-opacity=".14"/>')
    out.append(shape('fill="none" stroke="#fff" stroke-opacity=".18" stroke-width=".9"'))
    return "".join(out)


def strand(d, colour, width, dim=0):
    """Thread lying on cloth: a shadow under it and light along the top."""
    return (f'<path d="{d}" transform="translate(.4 1.3)" fill="none" stroke="#000" stroke-opacity=".38" stroke-width="{width + .3}" stroke-linecap="round"/>'
            f'<path d="{d}" fill="none" stroke="{colour}" stroke-width="{width}" stroke-linecap="round"/>'
            + (f'<path d="{d}" fill="none" stroke="#000" stroke-opacity="{dim}" stroke-width="{width}" stroke-linecap="round"/>' if dim else
               f'<path d="{d}" transform="translate(-.2 {-width * .22:.2f})" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="{width * .32:.2f}" stroke-linecap="round"/>'))


def run(r, x0, y0, x1, y1, colour, long=9, gap=5.5, width=2.4):
    """A line of running stitches, none of them quite the same."""
    d = math.hypot(x1 - x0, y1 - y0)
    n = max(1, round((d + gap) / (long + gap)))
    step = (d + gap) / n
    ux, uy = (x1 - x0) / d, (y1 - y0) / d
    line = holes = ""
    for i in range(n):
        s, t = i * step, (i + 1) * step - gap
        j, k = r.uniform(-.5, .5), r.uniform(-.5, .5)
        a, b = f"{x0 + ux * s - uy * j:.1f} {y0 + uy * s + ux * j:.1f}", f"{x0 + ux * t - uy * k:.1f} {y0 + uy * t + ux * k:.1f}"
        line += f"M{a}L{b}"
        holes += f"M{a}h.01M{b}h.01"
    return f'<path d="{holes}" stroke="#000" stroke-opacity=".42" stroke-width="{width + 1.4}" stroke-linecap="round"/>' + strand(line, colour, width)


def border(r, x, y, w, h, colour, inset=7.5, **how):
    a, b, c, d = x + inset, y + inset, x + w - inset, y + h - inset
    return (run(r, a + 3, b, c - 3, b, colour, **how) + run(r, c, b + 3, c, d - 3, colour, **how)
            + run(r, c - 3, d, a + 3, d, colour, **how) + run(r, a, d - 3, a, b + 3, colour, **how))


def crosses(r, spots, size, colour, width=2.6):
    """Cross stitches. The second thread always lies over the first."""
    under = over = ""
    for x, y in spots:
        a, b, c, d = (r.uniform(-.35, .35) for _ in range(4))
        under += f"M{x + a:.1f} {y + size + b:.1f}L{x + size + c:.1f} {y + d:.1f}"
        over += f"M{x + b:.1f} {y + c:.1f}L{x + size + d:.1f} {y + size + a:.1f}"
    return strand(under, colour, width, .2) + strand(over, colour, width)


def satin(text, x, y, size, colour, still=True):
    """Embroidered lettering."""
    face = write(text, x, y, size, colour, "big") + write(text, x, y, size, "url(#satin)", "big")
    if still:
        return f'<g filter="url(#raise)">{face}</g>'
    return write(text, x + .6, y + 1.8, size, "#000", "big", extra='fill-opacity=".3"') + face


def trace(points, step=1.0):
    """Walk a list of (x, y) at even steps, giving (x, y, direction)."""
    out, carry = [], 0
    for (x0, y0), (x1, y1) in zip(points, points[1:]):
        d = math.hypot(x1 - x0, y1 - y0)
        if not d:
            continue
        ux, uy = (x1 - x0) / d, (y1 - y0) / d
        s = carry
        while s < d:
            out.append((x0 + ux * s, y0 + uy * s, ux, uy))
            s += step
        carry = s - d
    return out


def curve(p0, p1, p2, p3, n=40):
    return [tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b + 3 * (1 - t) * t * t * c + t ** 3 * d
                  for a, b, c, d in zip(p0, p1, p2, p3)) for t in (i / n for i in range(n + 1))]


def twist(points, width):
    """The slanted marks that make a line look like spun yarn."""
    k, marks = width * .42, ""
    for x, y, ux, uy in trace(points, width * .72):
        # Lean each mark between across and along the yarn.
        ax, ay = (ux * .55 - uy) * k, (uy * .55 + ux) * k
        marks += f"M{x - ax:.1f} {y - ay:.1f}L{x + ax:.1f} {y + ay:.1f}"
    return marks


def needle(x, y, angle=0, size=96):
    k = size / 96
    return (f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle}) scale({k:.3f})"><path d="M0 0Q0 -4.4 9 -4L96 0L9 4Q0 4.4 0 0z" transform="translate(2 5)" opacity=".28"/>'
            '<path d="M0 0Q0 -4.4 9 -4L96 0L9 4Q0 4.4 0 0z" fill="url(#steel)" stroke="#4a4e66" stroke-width=".8"/><path d="M5 0h9" stroke="#3a3d52" stroke-width="2.2" stroke-linecap="round"/></g>')
