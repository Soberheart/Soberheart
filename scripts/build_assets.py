#!/usr/bin/env python3
"""Build the animated SVG assets used by the profile README.

Usage (from the repo root):
    npm install @fontsource/fredoka          # the headline font, OFL licence
    pip install fonttools uharfbuzz
    python3 scripts/build_assets.py assets node_modules

Writes assets/mascot.svg, assets/hello.svg and assets/walker.svg.
To change the headline, edit the two strings in build_hello() and rebuild.

Everything is original artwork drawn in code. Text is converted to outlines,
so the SVGs need no web font and render the same everywhere. Every animation
has a visible resting state, so a renderer that ignores CSS animation still
shows the complete picture.
"""
import math
import pathlib
import sys

import uharfbuzz as hb
from fontTools.pens.areaPen import AreaPen
from fontTools.pens.recordingPen import DecomposingRecordingPen, RecordingPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

OUT = pathlib.Path(sys.argv[1])
FONTS = pathlib.Path(sys.argv[2])
OUT.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------- palette
INK = "#3B2F63"      # outline
WHITE = "#FFFFFF"
PINK = "#FF6FAE"
PINK_L = "#FFB8D6"
LAV = "#B9A7FF"
LAV_L = "#EFE8FF"
MINT = "#7CF0E0"
CYAN = "#4CC3FF"
SCREEN = "#2B2452"
YEL = "#FFC83D"
VIOLET = "#7C6BF0"

REDUCED = (
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
)


def n(v):
    """Short number formatting for path data."""
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ================================================================= mascot
def star_points(cx, cy, r_out, r_in, k=5, rot=-90):
    pts = []
    for i in range(k * 2):
        r = r_out if i % 2 == 0 else r_in
        a = math.radians(rot + i * 180 / k)
        pts.append(f"{n(cx + r * math.cos(a))},{n(cy + r * math.sin(a))}")
    return " ".join(pts)


SPARK = "M0-12Q1.6-1.6 12 0Q1.6 1.6 0 12Q-1.6 1.6-12 0Q-1.6-1.6 0-12Z"
HEART = "M0 13C-15 2-21-8-15-16C-9-23-2-20 0-13C2-20 9-23 15-16C21-8 15 2 0 13Z"


def build_mascot():
    # static silhouette parts: (element without paint, fill)
    ear = "M100 114Q98 52 114 20Q152 34 192 74Z"
    ear_in = "M118 94Q117 60 123 42Q146 54 168 74Z"
    body = ("M146 254H254Q270 254 272 270L280 330Q283 356 256 356H144"
            "Q117 356 120 330L128 270Q130 254 146 254Z")
    skirt = "M120.6 322H279.4L280 330Q283 356 256 356H144Q117 356 120 330Z"

    def arm(with_star):
        """Arm in a local frame: shoulder at 0,0, pointing up."""
        parts = [
            ('<rect x="-11" y="-46" width="22" height="56" rx="11"', WHITE),
            ('<rect x="-19" y="-62" width="38" height="22" rx="9"', LAV),
        ]
        fingers = [
            ('<rect x="-19" y="-86" width="13" height="30" rx="6.5"', LAV),
            ('<rect x="6" y="-86" width="13" height="30" rx="6.5"', LAV),
        ]
        halo = "".join(
            f'{e} fill="{WHITE}" stroke="{WHITE}" stroke-width="13"/>'
            for e, _ in parts + fingers)
        main = "".join(
            f'{e} fill="{f}" stroke="{INK}" stroke-width="5"/>'
            for e, f in parts)
        fing = "".join(
            f'{e} fill="{f}" stroke="{INK}" stroke-width="5"/>'
            for e, f in fingers)
        if not with_star:
            return halo + main + fing
        pts = star_points(0, 0, 27, 12.5)
        star = (
            '<g transform="translate(0 -100)"><g class="star">'
            f'<polygon points="{pts}" fill="{WHITE}" stroke="{WHITE}" '
            'stroke-width="15" stroke-linejoin="round"/>'
            f'<polygon points="{pts}" fill="{YEL}" stroke="{INK}" '
            'stroke-width="5" stroke-linejoin="round"/>'
            '<circle cx="-7" cy="-6" r="4" fill="#FFF3C4"/>'
            "</g></g>")
        # star sits behind the finger tips so it reads as being held
        return halo + main + star + fing

    statics = [
        (f'<path d="{ear}"', WHITE),
        (f'<path d="{ear}" transform="matrix(-1 0 0 1 400 0)"', WHITE),
        ('<circle cx="78" cy="158" r="20"', PINK_L),
        ('<circle cx="322" cy="158" r="20"', PINK_L),
        ('<rect x="78" y="64" width="244" height="176" rx="58"', "url(#shell)"),
        ('<rect x="150" y="350" width="40" height="32" rx="15"', LAV),
        ('<rect x="210" y="350" width="40" height="32" rx="15"', LAV),
        ('<rect x="180" y="232" width="40" height="26" rx="7"', LAV),
        (f'<path d="{body}"', "url(#shell)"),
    ]
    halo = "".join(
        f'{e} fill="{WHITE}" stroke="{WHITE}" stroke-width="17" '
        'stroke-linejoin="round"/>' for e, _ in statics)

    def painted(i):
        e, f = statics[i]
        return (f'{e} fill="{f}" stroke="{INK}" stroke-width="6" '
                'stroke-linejoin="round"/>')

    ears = (painted(0) + painted(1)
            + f'<path d="{ear_in}" fill="{PINK_L}"/>'
            + f'<path d="{ear_in}" fill="{PINK_L}" '
              'transform="matrix(-1 0 0 1 400 0)"/>')
    cups = painted(2) + painted(3)
    head = painted(4)
    feet = painted(5) + painted(6)
    neck = painted(7)
    torso = (painted(8)
             + f'<path d="{skirt}" fill="{PINK_L}" stroke="{INK}" '
               'stroke-width="6" stroke-linejoin="round"/>'
             + '<g transform="translate(200 292)"><g class="beat">'
               f'<path d="{HEART}" fill="{PINK}" stroke="{INK}" '
               'stroke-width="4.5" stroke-linejoin="round"/>'
               '<circle cx="-8" cy="-11" r="3" fill="#FFD5E6"/></g></g>')

    face = f"""
<rect x="104" y="90" width="192" height="124" rx="38" fill="{SCREEN}" stroke="{INK}" stroke-width="5"/>
<g clip-path="url(#scr)"><path d="M118 86H164L128 218H82Z" fill="#fff" opacity=".07"/><path d="M176 86H192L156 218H140Z" fill="#fff" opacity=".05"/></g>
<g class="eyesN"><g class="blink">
<ellipse cx="160" cy="146" rx="17" ry="24" fill="url(#eye)"/><circle cx="153" cy="135" r="6.5" fill="#fff"/><circle cx="167" cy="157" r="3" fill="#fff" opacity=".85"/>
<ellipse cx="240" cy="146" rx="17" ry="24" fill="url(#eye)"/><circle cx="233" cy="135" r="6.5" fill="#fff"/><circle cx="247" cy="157" r="3" fill="#fff" opacity=".85"/>
</g></g>
<g class="eyesH" fill="none" stroke="{MINT}" stroke-width="8" stroke-linecap="round" stroke-linejoin="round">
<path d="M143 156Q160 128 177 156"/><path d="M223 156Q240 128 257 156"/></g>
<path d="M187 173q6.5 9 13 0q6.5 9 13 0" fill="none" stroke="{MINT}" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
<ellipse cx="128" cy="180" rx="14" ry="8" fill="{PINK}" opacity=".85"/><ellipse cx="272" cy="180" rx="14" ry="8" fill="{PINK}" opacity=".85"/>
"""

    sparks = "".join(
        f'<g transform="translate({x} {y}) scale({s})"><path class="tw" '
        f'style="animation-delay:{d}s" d="{SPARK}" fill="{c}"/></g>'
        for x, y, s, c, d in [
            (40, 74, 1.25, YEL, 0), (366, 100, 1.0, PINK, -1.1),
            (30, 330, 1.0, CYAN, -1.9), (368, 384, 1.15, YEL, -0.6),
            (56, 196, 0.7, PINK, -2.4)])

    css = f"""
.bob{{animation:bob 3.6s ease-in-out infinite}}
@keyframes bob{{0%,100%{{transform:translateY(0)}}50%{{transform:translateY(-10px)}}}}
.sh{{transform-box:fill-box;transform-origin:center;animation:sh 3.6s ease-in-out infinite}}
@keyframes sh{{0%,100%{{transform:scaleX(1)}}50%{{transform:scaleX(.8)}}}}
.wave{{animation:wave 1.5s ease-in-out infinite}}
@keyframes wave{{0%,100%{{transform:rotate(-14deg)}}50%{{transform:rotate(14deg)}}}}
.hold{{animation:hold 3.6s ease-in-out infinite}}
@keyframes hold{{0%,100%{{transform:rotate(3deg)}}50%{{transform:rotate(-3deg)}}}}
.star{{animation:star 2.4s ease-in-out infinite}}
@keyframes star{{0%,100%{{transform:rotate(-8deg) scale(1)}}50%{{transform:rotate(10deg) scale(1.12)}}}}
.beat{{animation:beat 1.2s ease-in-out infinite}}
@keyframes beat{{0%,60%,100%{{transform:scale(1)}}30%{{transform:scale(1.16)}}}}
.blink{{transform-origin:200px 146px;animation:blink 9s linear infinite}}
@keyframes blink{{0%,17%,23%,42%,48%,100%{{transform:scaleY(1)}}20%,45%{{transform:scaleY(.08)}}}}
.eyesN{{animation:eyesN 9s linear infinite}}
@keyframes eyesN{{0%,62%,86%,100%{{opacity:1}}63%,85%{{opacity:0}}}}
.eyesH{{opacity:0;animation:eyesH 9s linear infinite}}
@keyframes eyesH{{0%,62%,86%,100%{{opacity:0}}63%,85%{{opacity:1}}}}
.tw{{animation:tw 3.2s ease-in-out infinite}}
@keyframes tw{{0%,100%{{transform:scale(.35) rotate(0);opacity:.35}}50%{{transform:scale(1) rotate(45deg);opacity:1}}}}
.emote{{opacity:0;animation:emote 4.5s ease-out infinite}}
@keyframes emote{{0%,50%{{transform:translateY(8px) scale(.4);opacity:0}}62%{{opacity:1}}86%{{opacity:1}}100%{{transform:translateY(-34px) scale(1);opacity:0}}}}
{REDUCED}
"""

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 440" role="img" aria-labelledby="mt">
<title id="mt">An original chibi robot mascot with cat ears, waving and holding a star</title>
<defs>
<linearGradient id="shell" x1="0" y1="0" x2="0" y2="1"><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="{LAV_L}"/></linearGradient>
<linearGradient id="eye" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{MINT}"/><stop offset="1" stop-color="{CYAN}"/></linearGradient>
<clipPath id="scr"><rect x="104" y="90" width="192" height="124" rx="38"/></clipPath>
</defs>
<style>{css}</style>
<ellipse class="sh" cx="200" cy="418" rx="86" ry="11" fill="{LAV}" opacity=".45"/>
<g class="bob">
{halo}
{ears}{cups}{head}{face}
<g transform="translate(134 284) rotate(-52)"><g class="wave">{arm(False)}</g></g>
<g transform="translate(266 284) rotate(71)"><g class="hold">{arm(True)}</g></g>
{feet}{neck}{torso}
<g transform="translate(332 86)"><g class="emote"><path d="{HEART}" transform="scale(.9)" fill="{PINK}" stroke="{WHITE}" stroke-width="5" stroke-linejoin="round" paint-order="stroke"/></g></g>
</g>
{sparks}
</svg>
"""
    (OUT / "mascot.svg").write_text(svg, encoding="utf-8")


# =================================================================== text
class Face:
    def __init__(self, path):
        self.tt = TTFont(str(path))
        self.gs = self.tt.getGlyphSet()
        self.upm = self.tt["head"].unitsPerEm
        # HarfBuzz cannot read WOFF, so hand it the uncompressed sfnt
        import io
        raw = TTFont(str(path))
        raw.flavor = None
        buf = io.BytesIO()
        raw.save(buf)
        self.hbfont = hb.Font(hb.Face(buf.getvalue()))

    def outer(self, name, s):
        """Path of the glyph's outer contours only, so counters are filled."""
        rec = DecomposingRecordingPen(self.gs)
        self.gs[name].draw(rec)
        contours, cur = [], []
        for op in rec.value:
            cur.append(op)
            if op[0] in ("closePath", "endPath"):
                contours.append(cur)
                cur = []
        if not contours:
            return ""
        areas = []
        for c in contours:
            ap = AreaPen(self.gs)
            r = RecordingPen()
            r.value = c
            r.replay(ap)
            areas.append(ap.value)
        sign = 1 if max(areas, key=abs) > 0 else -1
        pen = SVGPathPen(self.gs, ntos=n)
        tp = TransformPen(pen, (s, 0, 0, -s, 0, 0))
        for c, a in zip(contours, areas):
            if a * sign > 0:
                r = RecordingPen()
                r.value = c
                r.replay(tp)
        return pen.getCommands()

    def shape(self, text, size, tracking=0.0):
        """Return ([(glyph, x, path_d, outer_d)], width); baseline at y=0."""
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hbfont, buf, {"kern": True, "liga": False})
        s = size / self.upm
        x = 0.0
        out = []
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            name = self.tt.getGlyphName(info.codepoint)
            if name == ".notdef":
                raise ValueError(f"missing glyph in {text!r}")
            pen = SVGPathPen(self.gs, ntos=n)
            self.gs[name].draw(TransformPen(pen, (s, 0, 0, -s, 0, 0)))
            out.append((name, x + pos.x_offset * s, pen.getCommands(),
                        self.outer(name, s)))
            x += pos.x_advance * s + tracking
        return out, x - tracking


def build_hello():
    W, H = 1300, 210
    f1 = Face(FONTS / "@fontsource/fredoka/files/fredoka-latin-700-normal.woff")
    f2 = Face(FONTS / "@fontsource/fredoka/files/fredoka-latin-500-normal.woff")
    line1, w1 = f1.shape("Hi hi~ I'm Soberheart", 92, tracking=5)
    line2, w2 = f2.shape("I make robots move, then make the figures pretty", 47)
    assert w1 < W - 120 and w2 < W - 120, (w1, w2)
    x1, y1 = (W - w1) / 2, 104
    x2, y2 = (W - w2) / 2 - 22, 178     # leave room for the end star

    defs, ids = [], {}

    def ref(prefix, name, d):
        key = (prefix, name)
        if key not in ids:
            ids[key] = f"{prefix}{len(ids)}"
            defs.append(f'<path id="{ids[key]}" d="{d}"/>')
        return ids[key]

    t = 0.5
    halo, main, small = [], [], []
    for name, x, d, do in line1:
        if d:
            g = (f'<g transform="translate({n(x1 + x)} {y1})">'
                 f'<g class="c" style="animation-delay:{t:.2f}s">')
            halo.append(f'{g}<use href="#{ref("h", name, do)}"/></g></g>')
            main.append(f'{g}<use href="#{ref("a", name, d)}"/></g></g>')
        t += 0.085
    t += 0.45
    for name, x, d, _ in line2:
        if d:
            small.append(
                f'<g transform="translate({n(x2 + x)} {y2})">'
                f'<g class="c" style="animation-delay:{t:.2f}s">'
                f'<use href="#{ref("b", name, d)}"/></g></g>')
        t += 0.042
    t_end = t + 0.15
    star = star_points(0, 0, 19, 8.6)
    sx, sy = x2 + w2 + 30, y2 - 15

    sparks = "".join(
        f'<g transform="translate({x} {y}) scale({s})"><path class="tw" '
        f'style="animation-delay:{d}s" d="{SPARK}" fill="{c}"/></g>'
        for x, y, s, c, d in [
            (x1 - 52, 44, 1.5, YEL, 0), (x1 - 18, 112, 0.9, PINK, -1.3),
            (x1 + w1 + 46, 38, 1.2, CYAN, -0.7),
            (x1 + w1 + 22, 108, 1.6, YEL, -2.0)])

    css = f"""
.c{{transform-box:fill-box;transform-origin:50% 100%;animation:pop .5s cubic-bezier(.34,1.56,.64,1) both}}
@keyframes pop{{0%{{opacity:0;transform:translateY(22px) scale(.3)}}100%{{opacity:1;transform:none}}}}
.end{{animation:pop .6s cubic-bezier(.34,1.56,.64,1) {t_end:.2f}s both}}
.spin{{animation:spin 2.6s ease-in-out {t_end + .6:.2f}s infinite}}
@keyframes spin{{0%,100%{{transform:rotate(-10deg) scale(1)}}50%{{transform:rotate(14deg) scale(1.18)}}}}
.tw{{animation:tw 3.2s ease-in-out infinite}}
@keyframes tw{{0%,100%{{transform:scale(.35) rotate(0);opacity:.35}}50%{{transform:scale(1) rotate(45deg);opacity:1}}}}
{REDUCED}
"""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="ht">
<title id="ht">Hi hi~ I'm Soberheart. I make robots move, then make the figures pretty.</title>
<defs><linearGradient id="pk" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#FF9BCB"/><stop offset="1" stop-color="#FF5FA2"/></linearGradient>{''.join(defs)}</defs>
<style>{css}</style>
<g fill="{WHITE}" stroke="{WHITE}" stroke-width="20" stroke-linejoin="round">{''.join(halo)}</g>
<g fill="url(#pk)" stroke="{INK}" stroke-width="9" stroke-linejoin="round" paint-order="stroke">{''.join(main)}</g>
<g fill="{VIOLET}">{''.join(small)}</g>
<g transform="translate({n(sx)} {n(sy)})"><g class="end"><g class="spin"><polygon points="{star}" fill="{WHITE}" stroke="{WHITE}" stroke-width="12" stroke-linejoin="round"/><polygon points="{star}" fill="{YEL}" stroke="{INK}" stroke-width="4.5" stroke-linejoin="round"/></g></g></g>
{sparks}
</svg>
"""
    (OUT / "hello.svg").write_text(svg, encoding="utf-8")


# ================================================================= walker
SPRITE_BODY = [
    "..kk......kk..",
    ".kppk....kppk.",
    ".kwwkkkkkkwwk.",
    "kwwwwwwwwwwwwk",
    "kwsssssssssswk",
    "kwssmssssmsswk",
    "kwssmssssmsswk",
    "kwsssssssssswk",
    "kwwwwwwwwwwwwk",
    ".kkkkkkkkkkkk.",
    "...kwwwwwwk...",
    "...kwwppwwk...",
    "...kkkkkkkk...",
]
LEGS_A = ["...ll....ll...", "...ll....ll..."]
LEGS_B = ["....ll..ll....", "...ll....ll..."]
PIX = {"k": INK, "w": WHITE, "p": PINK, "s": SCREEN, "m": MINT, "y": YEL,
       "c": CYAN, "l": LAV}
PIX_STAR = ["..y..", ".yyy.", "yyyyy", ".yyy.", ".y.y."]
PIX_HEART = [".p.p.", "ppppp", "ppppp", ".ppp.", "..p.."]


def pixels(rows, px, ox=0, oy=0):
    out = []
    for r, row in enumerate(rows):
        c = 0
        while c < len(row):
            ch = row[c]
            if ch == ".":
                c += 1
                continue
            e = c
            while e < len(row) and row[e] == ch:
                e += 1
            out.append(
                f'<rect x="{ox + c * px}" y="{oy + r * px}" '
                f'width="{(e - c) * px}" height="{px}" fill="{PIX[ch]}"/>')
            c = e
    return "".join(out)


def build_walker():
    px = 3
    W, H = 360, 48
    sw = len(SPRITE_BODY[0]) * px                    # sprite width
    body = pixels(SPRITE_BODY, px)
    la = pixels(LEGS_A, px, oy=len(SPRITE_BODY) * px)
    lb = pixels(LEGS_B, px, oy=len(SPRITE_BODY) * px)
    x0, x1 = 44, W - 44 - sw
    half = (x1 - x0) // 2
    dots = "".join(
        f'<rect class="d" style="animation-delay:{-i * .35:.2f}s" '
        f'x="{x}" y="38" width="3" height="3" fill="{c}"/>'
        for i, (x, c) in enumerate(
            (x, [LAV, PINK, CYAN][i % 3])
            for i, x in enumerate(range(60, W - 60, 24))))
    css = f"""
.go{{animation:go 11s linear infinite}}
@keyframes go{{0%{{transform:translateX({-half}px)}}48%,50%{{transform:translateX({half}px)}}98%,100%{{transform:translateX({-half}px)}}}}
.flip{{transform-origin:{sw / 2}px 0;animation:flip 11s steps(1) infinite}}
@keyframes flip{{0%{{transform:scaleX(1)}}49%{{transform:scaleX(-1)}}99%{{transform:scaleX(1)}}}}
.hop{{animation:hop .36s steps(1) infinite}}
@keyframes hop{{0%{{transform:translateY(0)}}50%{{transform:translateY(-3px)}}}}
.la{{animation:la .36s steps(1) infinite}}
@keyframes la{{0%{{opacity:1}}50%{{opacity:0}}}}
.lb{{opacity:0;animation:lb .36s steps(1) infinite}}
@keyframes lb{{0%{{opacity:0}}50%{{opacity:1}}}}
.bo{{animation:bo 1.2s steps(2) infinite}}
@keyframes bo{{0%{{transform:translateY(0)}}50%{{transform:translateY(-3px)}}}}
.d{{animation:d 2.1s steps(1) infinite}}
@keyframes d{{0%{{opacity:.25}}50%{{opacity:1}}}}
{REDUCED}
"""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="wt" shape-rendering="crispEdges">
<title id="wt">A tiny pixel robot walking between a heart and a star</title>
<style>{css}</style>
{dots}
<g transform="translate(12 12)"><g class="bo">{pixels(PIX_HEART, px)}</g></g>
<g transform="translate({W - 12 - 5 * px} 12)"><g class="bo" style="animation-delay:-.6s">{pixels(PIX_STAR, px)}</g></g>
<g transform="translate({(x0 + x1) // 2} 0)"><g class="go"><g class="flip"><g class="hop">{body}<g class="la">{la}</g><g class="lb">{lb}</g></g></g></g></g>
</svg>
"""
    (OUT / "walker.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    build_mascot()
    build_hello()
    build_walker()
    for p in sorted(OUT.glob("*.svg")):
        print(f"{p.name}: {p.stat().st_size / 1024:.1f} KB")
