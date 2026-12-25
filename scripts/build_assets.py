#!/usr/bin/env python3
"""Build the animated SVG assets used by the profile README.

Usage (from the repo root):
    npm install @fontsource/fredoka          # the title font, OFL licence
    pip install fonttools uharfbuzz
    python3 scripts/build_assets.py assets node_modules

Writes assets/banner.svg, assets/mascot.svg and assets/footer.svg.
To change the title, edit TITLE below and rebuild.

Everything is original artwork drawn in code. Text is converted to outlines,
so the SVGs need no web font and render the same everywhere. Colours are
mid-tones that read on both the light and the dark GitHub theme. Every
animation has a visible resting state, so a renderer that ignores CSS
animation still shows the complete picture.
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
PLUM = "#7E6BB8"     # title and line art; reads on white and on dark
SOFT_PINK = "#F4A3C4"
SOFT_LAV = "#C9BBF2"
SOFT_YEL = "#FFC94D"
TITLE = "Soberheart"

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


def build_banner():
    W, H = 1200, 240
    face = Face(FONTS / "@fontsource/fredoka/files/fredoka-latin-700-normal.woff")
    glyphs, tw = face.shape(TITLE, 108, tracking=4)
    tx, ty = (W - tw) / 2, 142

    defs, ids = [], {}
    letters = []
    for i, (name, x, d, _) in enumerate(glyphs):
        if not d:
            continue
        if name not in ids:
            ids[name] = f"g{len(ids)}"
            defs.append(f'<path id="{ids[name]}" d="{d}"/>')
        letters.append(
            f'<g transform="translate({n(tx + x)} {ty})"><g class="c" '
            f'style="animation-delay:{0.25 + i * 0.07:.2f}s">'
            f'<use href="#{ids[name]}"/></g></g>')

    def ornament(kind, color, y):
        if kind == "star":
            return (f'<polygon points="{star_points(0, y + 15, 15, 7)}" '
                    f'fill="{color}" stroke="{color}" stroke-width="5" '
                    'stroke-linejoin="round"/>')
        if kind == "heart":
            return (f'<path d="{HEART}" transform="translate(0 {y + 17}) '
                    f'scale(.82)" fill="{color}"/>')
        if kind == "spark":
            return (f'<path d="{SPARK}" transform="translate(0 {y + 14}) '
                    f'scale(1.15)" fill="{color}"/>')
        return f'<circle cx="0" cy="{y + 8}" r="7.5" fill="{color}"/>'

    def hang(x, length, kind, color, dur, delay):
        return (
            f'<g transform="translate({x} 0)"><g class="sway" '
            f'style="animation-duration:{dur}s;animation-delay:{delay}s">'
            f'<line x1="0" y1="-8" x2="0" y2="{length}" stroke="{SOFT_LAV}" '
            'stroke-width="2.5" stroke-linecap="round"/>'
            f'{ornament(kind, color, length)}</g></g>')

    left = [(58, 62, "star", SOFT_YEL, 5.2, 0), (116, 112, "heart", SOFT_PINK, 6.1, -1.5),
            (172, 40, "dot", SOFT_LAV, 4.6, -0.8), (228, 80, "spark", SOFT_PINK, 5.7, -2.6),
            (282, 26, "dot", SOFT_YEL, 4.9, -3.1)]
    right = [(W - 58, 56, "heart", SOFT_PINK, 5.6, -0.4), (W - 116, 106, "star", SOFT_YEL, 6.3, -2.2),
             (W - 172, 38, "dot", SOFT_PINK, 4.7, -1.2), (W - 228, 84, "spark", SOFT_YEL, 5.4, -3.4),
             (W - 282, 28, "dot", SOFT_LAV, 5.0, -0.9)]
    hangs = "".join(hang(*h) for h in left + right)

    # dotted path under the title: a start waypoint, a curve, a star at the goal
    px0, px1, py = tx + 6, tx + tw - 22, 196
    path = f"M{n(px0 + 14)} {py}Q{W / 2} {py + 30} {n(px1 - 18)} {py}"
    trail = (
        f'<circle cx="{n(px0)}" cy="{py}" r="7" fill="none" stroke="{SOFT_PINK}" stroke-width="4"/>'
        f'<path class="dash" d="{path}" fill="none" stroke="{SOFT_LAV}" stroke-width="4" '
        'stroke-linecap="round" stroke-dasharray="0.1 14"/>'
        f'<g transform="translate({n(px1)} {py - 2})"><g class="twk">'
        f'<polygon points="{star_points(0, 0, 13, 6)}" fill="{SOFT_YEL}" stroke="{SOFT_YEL}" '
        'stroke-width="4" stroke-linejoin="round"/></g></g>')

    sparks = "".join(
        f'<g transform="translate({n(x)} {y}) scale({s})"><path class="tw" '
        f'style="animation-delay:{d}s" d="{SPARK}" fill="{c}"/></g>'
        for x, y, s, c, d in [(tx - 44, 92, 1.3, SOFT_PINK, 0),
                              (tx + tw + 40, 118, 1.1, SOFT_YEL, -1.4),
                              (tx + tw + 14, 62, 0.7, SOFT_LAV, -2.3)])

    # slow drifting confetti; each piece rests at (x, y) and drifts around it
    bits = []
    for i, (x, y, kind) in enumerate([(338, 34, "s"), (452, 214, "d"), (540, 22, "d"),
                                      (668, 40, "s"), (752, 222, "d"), (862, 30, "d"),
                                      (384, 176, "d"), (826, 170, "s")]):
        c = [SOFT_PINK, SOFT_LAV, SOFT_YEL][i % 3]
        shape = (f'<path d="{SPARK}" transform="scale(.5)" fill="{c}"/>' if kind == "s"
                 else f'<circle r="3.5" fill="{c}"/>')
        bits.append(
            f'<g transform="translate({x} {y})"><g class="drift" '
            f'style="animation-duration:{7 + i % 4 * 1.3:.1f}s;animation-delay:{-i * 1.1:.1f}s">'
            f'{shape}</g></g>')

    css = f"""
.c{{animation:rise .7s cubic-bezier(.2,.8,.2,1) both}}
@keyframes rise{{0%{{opacity:0;transform:translateY(14px)}}100%{{opacity:1;transform:none}}}}
.sway{{animation:sway 5s ease-in-out infinite}}
@keyframes sway{{0%,100%{{transform:rotate(-3deg)}}50%{{transform:rotate(3deg)}}}}
.dash{{animation:dash 2.4s linear infinite}}
@keyframes dash{{to{{stroke-dashoffset:-14.1}}}}
.twk{{animation:twk 2.6s ease-in-out infinite}}
@keyframes twk{{0%,100%{{transform:rotate(-8deg) scale(1)}}50%{{transform:rotate(10deg) scale(1.15)}}}}
.tw{{animation:tw 3.4s ease-in-out infinite}}
@keyframes tw{{0%,100%{{transform:scale(.45) rotate(0);opacity:.45}}50%{{transform:scale(1) rotate(45deg);opacity:1}}}}
.drift{{opacity:.75;animation:drift 8s ease-in-out infinite}}
@keyframes drift{{0%,100%{{transform:translate(0,-7px) rotate(0);opacity:.35}}50%{{transform:translate(6px,7px) rotate(60deg);opacity:.9}}}}
{REDUCED}
"""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="bt">
<title id="bt">{TITLE}</title>
<defs>{''.join(defs)}</defs>
<style>{css}</style>
{hangs}
{''.join(bits)}
<g fill="{PLUM}">{''.join(letters)}</g>
{trail}
{sparks}
</svg>
"""
    (OUT / "banner.svg").write_text(svg, encoding="utf-8")


def build_footer():
    W, H = 1200, 210
    ground = 180
    sx, sy = 500, ground - 38            # shoulder joint
    line = f'stroke="{PLUM}" stroke-width="4.5" stroke-linejoin="round"'

    def block(x, y, color):
        return f'<rect x="{x}" y="{y}" width="32" height="32" rx="7" fill="{color}" {line}/>'

    stack_x = 724
    arm = f"""
<g transform="translate({sx} {sy})">
<g class="a1"><g transform="rotate(20)">
<rect x="-8" y="-86" width="16" height="94" rx="8" fill="{LAV_L}" {line}/>
<g transform="translate(0 -86)">
<g class="a2"><g transform="rotate(95)">
<rect x="-7" y="-78" width="14" height="86" rx="7" fill="{LAV_L}" {line}/>
<g transform="translate(0 -78) rotate(65)">
<rect x="-14" y="-50" width="28" height="28" rx="6.5" fill="{SOFT_PINK}" {line}/>
<rect x="-19" y="-30" width="8" height="26" rx="4" fill="{SOFT_LAV}" {line}/>
<rect x="11" y="-30" width="8" height="26" rx="4" fill="{SOFT_LAV}" {line}/>
<rect x="-19" y="-9" width="38" height="11" rx="5.5" fill="{SOFT_LAV}" {line}/>
</g>
<circle cx="0" cy="-78" r="7" fill="{SOFT_PINK}" {line}/>
</g></g>
<circle r="9" fill="{SOFT_PINK}" {line}/>
</g>
</g></g>
<rect x="-15" y="6" width="30" height="24" rx="5" fill="{LAV_L}" {line}/>
<rect x="-38" y="26" width="76" height="12" rx="6" fill="{SOFT_LAV}" {line}/>
<circle r="11.5" fill="{SOFT_PINK}" {line}/>
</g>"""
    scene = f"""
<path d="M330 {ground}H870" fill="none" stroke="{SOFT_LAV}" stroke-width="4.5" stroke-linecap="round"/>
<path d="M290 {ground}h14M896 {ground}h14" fill="none" stroke="{SOFT_LAV}" stroke-width="4.5" stroke-linecap="round"/>
{block(stack_x, ground - 34, SOFT_LAV)}
{block(stack_x, ground - 66, SOFT_YEL)}
<rect class="ghost" x="{stack_x}" y="{ground - 98}" width="32" height="32" rx="7" fill="none" stroke="{SOFT_PINK}" stroke-width="4" stroke-dasharray="7 7" stroke-linecap="round"/>
<path class="dash" d="M{sx + 122} {sy - 34}Q{sx + 170} {sy - 96} {stack_x + 12} {ground - 112}" fill="none" stroke="{SOFT_LAV}" stroke-width="4" stroke-linecap="round" stroke-dasharray="0.1 13"/>
{arm}
"""
    sparks = "".join(
        f'<g transform="translate({x} {y}) scale({s})"><path class="tw" '
        f'style="animation-delay:{d}s" d="{SPARK}" fill="{c}"/></g>'
        for x, y, s, c, d in [(stack_x + 64, ground - 104, 1.0, SOFT_YEL, 0),
                              (stack_x + 96, ground - 52, 0.7, SOFT_PINK, -1.2),
                              (sx - 86, ground - 96, 0.8, SOFT_PINK, -2.0),
                              (sx - 128, ground - 40, 0.6, SOFT_YEL, -0.7)])
    css = f"""
.a1{{animation:a1 5s ease-in-out infinite}}
@keyframes a1{{0%,100%{{transform:rotate(-2.5deg)}}50%{{transform:rotate(2.5deg)}}}}
.a2{{animation:a2 5s ease-in-out -1.2s infinite}}
@keyframes a2{{0%,100%{{transform:rotate(3deg)}}50%{{transform:rotate(-3deg)}}}}
.dash{{animation:dash 2.2s linear infinite}}
@keyframes dash{{to{{stroke-dashoffset:-13.1}}}}
.ghost{{animation:ghost 2.6s ease-in-out infinite}}
@keyframes ghost{{0%,100%{{opacity:.45}}50%{{opacity:1}}}}
.tw{{animation:tw 3.4s ease-in-out infinite}}
@keyframes tw{{0%,100%{{transform:scale(.45) rotate(0);opacity:.45}}50%{{transform:scale(1) rotate(45deg);opacity:1}}}}
{REDUCED}
"""
    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="270 0 660 {H}" role="img" aria-labelledby="ft">
<title id="ft">A small robot arm stacking blocks</title>
<style>{css}</style>
{scene}
{sparks}
</svg>
"""
    (OUT / "footer.svg").write_text(svg, encoding="utf-8")


if __name__ == "__main__":
    build_banner()
    build_mascot()
    build_footer()
    for p in sorted(OUT.glob("*.svg")):
        print(f"{p.name}: {p.stat().st_size / 1024:.1f} KB")
