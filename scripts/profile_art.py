"""SVG drawing primitives, pixel sprites and motion for the seaside profile."""

from contextlib import contextmanager
from html import escape
from pathlib import Path

CSS = Path(__file__).with_name("profile_motion.css").read_text()
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',Arial,sans-serif"
MONO = "Menlo,Consolas,'PingFang SC',monospace"


PAPER = "#f2faff"
INK = "#153956"
MUTED = "#415d76"
RULE = "#badcef"
COLORS = ("#7245bf", "#1069ae", "#007b70")  # Agent, cloud, inference


def fx(name, delay=0, seconds=None):
    # Keep staggered elements on a common 50 ms grid, including negative start phases.
    delay = round(delay * 20) / 20
    timing = f"animation-duration:{seconds}s;" if seconds else ""
    if seconds:
        steps = 5 if name == "blink" else 20
        timing += f"--frames:{round(steps * seconds)};"
    return f'class="{name}" style="{timing}animation-delay:{-delay:g}s"'


class Canvas:
    def __init__(self, height):
        self.h = height
        self.parts = []
        self.rect(0, 0, 880, height, PAPER)

    def add(self, value):
        self.parts.append(value)

    @contextmanager
    def group(self, x=0, y=0, scale=1, extra=""):
        self.add(f'<g transform="translate({x} {y}) scale({scale})" {extra}>')
        yield
        self.add("</g>")

    def rect(self, x, y, w, h, fill, r=0, extra=""):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" {extra}/>')

    def dot(self, x, y, r, fill, extra=""):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}" {extra}/>')

    def path(self, d, color, width=1, fill="none", extra=""):
        self.add(
            f'<path d="{d}" fill="{fill}" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round" {extra}/>'
        )

    def text(self, x, y, label, size=14, color=None, bold=400, anchor="start", font=SANS):
        self.add(
            f'<text x="{x}" y="{y}" fill="{color or INK}" font-size="{size}" font-family="{font}" font-weight="{bold}" text-anchor="{anchor}">{escape(label)}</text>'
        )

    def title(self, x, y, label, size=21, anchor="start", color=None):
        self.text(x, y, label, size, color, 700, anchor)

    def trace(self, d, color, phase=0, period=2.8, width=3, dash=9):
        attr = fx("run", phase, period) + ' pathLength="100" stroke-linecap="round"'
        self.add(
            f'<path d="{d}" stroke="{color}" fill="none" stroke-width="{width}" stroke-dasharray="{dash} {112 - dash}" {attr}/>'
        )

    def track(self, d, color, phase=0, width=3):
        self.path(d, color, 1.5, extra='opacity=".32"')
        self.trace(d, color, phase, width=width)

    def save(self, path, title, desc):
        svg = (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="880" height="{self.h}" viewBox="0 0 880 {self.h}" role="img" aria-labelledby="title desc">\n'
            f'<title id="title">{escape(title)}</title><desc id="desc">{escape(desc)}</desc>\n'
            + "<defs>"
            + f"<style>{CSS}</style></defs>\n"
            + "\n".join(self.parts)
            + "\n</svg>\n"
        )
        path.write_text(svg)


def sparkle(s, x, y, accent, delay=0, scale=1):
    with s.group(x, y, scale):
        s.path(
            "M-7 -1H-2V-3H-1V-8H1V-3H2V-1H7V1H2V3H1V8H-1V3H-2V1H-7Z", "none", 0, accent, fx("blink", delay, 2)
        )


def robot(s):
    """A ceramic shell, a dark visor and two independently lit jets."""
    with s.group(extra=fx("jump")):
        ink = "#533c89"
        s.path("M0 -23V-38", ink, 3)
        s.rect(-5, -43, 10, 10, ink, 2)
        s.rect(-3, -42, 6, 6, "#ffad62", extra=fx("blink", 0, 2))
        for x in (-45, 32):
            s.rect(x, -13, 13, 25, ink, 3)
            s.rect(x + 3, -10, 7, 16, "#af91ff")
        s.path("M-35 -15H-29V-22H-21V-25H21V-22H29V-15H35V14H28V20H18V25H-18V20H-28V14H-35Z", ink, 3, "white")
        s.path("M-32 8H32V12H26V18H16V23H-16V18H-26V12H-32Z", "none", 0, "#b4abff")
        s.rect(-25, -14, 50, 29, ink, 8)
        for sign in (-1, 1):
            s.rect(10 * sign - 3, -7, 6, 13, "#96f3ff", 2, fx("blink", 0, 2))
            s.rect(18 * sign - 6, 24, 12, 6, ink, 1)
            s.rect(18 * sign - 4, 31, 8, 10, "#fb9e4f", extra=fx("meter", 0.2 * sign))
        s.rect(-4, 5, 8, 2, "#fbcbde")


def cloud(s):
    with s.group(extra=fx("jump", 1)):
        s.path(
            "M-43 -10V-26H-35V-32H-19V-40H-13V-45H10V-39H17V-32H27V-26H38V-20H43V-10Z",
            "#2860a6",
            3,
            "#85d8ff",
        )
        s.path("M-27 -26H-13V-35H3", "white", 4)
        s.path("M-37 -14H37", "#4aa5ea", 4)
    for x in (-46, 5):
        s.track(f"M{x + 20} -9V11", "#216ac6", x % 3, 4)
        for i in range(3):
            y = 8 + i * 11
            s.rect(x, y, 40, 10, "#e3f5ff", extra='stroke="#125481" stroke-width="2"')
            s.rect(x + 4, y + 3, 15, 4, "#5d95c6")
            s.rect(x + 29, y + 2, 6, 6, "#04ac89", extra=fx("blink", i * 0.55 + x / 28))


def cache(s):
    for i in range(4):
        with s.group(0, 24 - i * 17), s.group(extra=fx("jump", i * 0.35)):
            s.path("M-48 0L0 -14 48 0 0 14Z", "#08695c", 2, "#99f3ce")
            s.path("M-48 0V7L0 21 48 7V0L0 14Z", "#08695c", 2, "#36b79a")
            s.trace("M-48 0L0 14 48 0", "white", i * 0.45, 2.1, 4, 18)
            for x in (-16, 0, 16):
                s.rect(x - 4, -1, 7, 3, "#4bceb0")


def sprite(s, role, x, y, scale=1):
    with s.group(x, y, scale):
        (robot, cloud, cache)[role](s)


def puff(s, x, y, scale=1):
    with s.group(x, y, scale), s.group(extra=fx("breeze", x % 7)):
        s.path("M-48 0V-6H-36V-14H-17V-24H7V-20H14V-11H31V-5H46V0Z", "none", 0, "#fff")
        s.rect(-37, 0, 54, 3, "#b8e1ef")


def sea(s, depth):
    """Short loops of light over the water, with only one moving boat."""
    y = s.h - depth
    s.rect(0, y, 880, depth, "#c8efff")
    for i in range(3):
        band = y + depth * (i + 1) // 4
        s.rect(0, band, 880, s.h - band, ("#a1e5f8", "#6cd0ee", "#3ba9db")[i])
        for j in range(10):
            s.rect(j * 90 + 19 * (i % 2), band + 2, 9 + (j * 11) % 40, 3, "#eefeff")
        s.trace(f"M0 {band + 4}H880", "white", i * 1.8, 7, 2, 6)
    with s.group(700, y + 4), s.group(extra=fx("sail")):
        s.path("M-22 -1H22L13 8H-14Z", "#315478", 2, "#f58458")
        s.path("M0 -2V-38L-17 -6H0M5 -29L17 -7H5Z", "#315478", 1.5, "white")
