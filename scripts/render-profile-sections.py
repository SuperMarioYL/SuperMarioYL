#!/usr/bin/env python3
"""Regenerate the 12 animated README assets with Python 3 and cwebp.

Run python3 scripts/render-profile-sections.py. Only files in assets/ are written.
The two README files own the links, image descriptions and surrounding paragraphs.
"""

import re
from base64 import b64encode
from pathlib import Path
from subprocess import check_output

from profile_art import (
    COLORS,
    INK,
    MONO,
    MUTED,
    RULE,
    Canvas,
    fx,
    puff,
    sea,
    sparkle,
    sprite,
)
from profile_content import (
    AGENT,
    CACHE,
    CLOUD,
    KV_TIERS,
    TECH_STACK,
    TITLES,
    Profile,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"


def wordmark(s, x, y, unit):
    """A stepped Leo signature that renders identically without a pixel font."""
    rows = (
        "11000000000000000",
        "11000000000000000",
        "11000001110001110",
        "11000011011011011",
        "11000011111011011",
        "11000011000011011",
        "11111001111001110",
    )
    pixels = "".join(
        f"M{i} {j}h1v1h-1Z" for j, row in enumerate(rows) for i, ch in enumerate(row) if ch == "1"
    )
    with s.group(x, y, unit):
        s.path(pixels, "none", 0, COLORS[CLOUD], 'transform="translate(.35 .45)" opacity=".20"')
        s.path(pixels, "none", 0, INK)


def seaside(s):
    s.trace("M123 149C121 127 241 106 247 139S123 177 123 149Z", "#fff", 1.4, 3.1, 4)
    for x, y in ((147, 164), (236, 127)):
        s.dot(x, y, 11, "none", 'stroke="#fff3fc" stroke-width="2" ' + fx("radar", x * 0.15))
    for i in range(3):
        s.trace(f"M664 {103 + i * 30}l61 13 56 -18", "#fffeeb", i * 0.45, 2.6, 3, 20)
    s.trace("M545 238H577L588 249H608L621 236H639", "#fff", 0, 2.4, 4, 19)
    for i, x in enumerate((301, 332, 370, 521, 582)):
        s.trace(f"M{x} {153 + (i % 3) * 12}h31", "#fff", i * 0.6, 3, 2.5, 22)


def animate_scene(s, y, encoded, height):
    """Leave the original illustration and the text stationary. Animate its lights and weather."""
    s.add(
        f'<image y="{y}" width="880" height="{height}" href="data:image/webp;base64,{encoded}" preserveAspectRatio="xMidYMid slice"/>'
    )
    with s.group(0, y):
        seaside(s)
        racks, top, gap, origin = (403, 486), 187, 18, 127
        for j, x in enumerate(racks):
            for i in range(3):
                width = 16
                s.rect(
                    x - width / 2,
                    top + i * gap - 1.5,
                    width,
                    3,
                    "white",
                    extra=fx("blink", j * 0.5 + i * 0.36, 1.6),
                )
            s.trace(f"M{442 + j * 5} {origin}L{x} {top - 15}", "#fcffff", j * 0.6, 1.8, 3.5, 23)
        for i, (x, yy) in enumerate(((118, 55), (324, 52), (603, 43), (755, 72), (661, 124))):
            sparkle(s, x, yy, "white", i * 0.7, 0.94)


def cover(content, encoded):
    cn = content.lang == "cn"
    slogan = "AI 系统，为生产而打造。" if cn else "AI systems, made to run in production."
    credit = (
        "Bison 构建者   ·   两本工程手册作者"
        if cn
        else "Builder of Bison   ·   Author of 2 engineering cookbooks"
    )
    layers = "一个技术栈 · 三个层次" if cn else "one stack · three layers"
    top, height = 85, 293
    y = top + height
    s = Canvas(y + 135)
    wordmark(s, 34, 19, 6)
    s.title(168, 51, slogan, 21)
    for i, x in enumerate((742, 778, 814)):
        sparkle(s, x, 41, COLORS[i], i * 0.46, 1.32)
    animate_scene(s, top, encoded, height)
    for role in range(3):
        x = (150, 440, 730)[role]
        name, level = content.labels[role]
        detail = content.details[role]
        c = COLORS[role]
        if role:
            s.rect(x - 145, y + 19, 1, 60, RULE)
        s.text(x, y + 25, level, 12, c, 650, "middle", MONO)
        s.title(x, y + 52, name, 20, "middle")
        s.text(x, y + 76, detail, 14, MUTED, 500, "middle")
        s.track(f"M{x - 108} {y + 91}h216", c, role * 0.76, 2)
    s.text(35, y + 119, credit, 13, MUTED, 500)
    s.text(845, y + 119, layers, 12, MUTED, 500, "end", MONO)
    return s


def node(s, x, y, w, label, role, detail="", phase=0):
    """Keep names still. The light under the label shows the node responding."""
    c = COLORS[role]
    h = 52 if detail else 34
    r = 2
    s.rect(x, y + 3, w, h, RULE, r)
    s.rect(x, y, w, h, "#ffffff", r, f'stroke="{c}" stroke-opacity=".65"')
    s.rect(x, y, w, h, c, r, 'fill-opacity=".18" ' + fx("response", phase))
    s.rect(x + 8, y + h - 3, w - 16, 3, c, 1, fx("response", phase))
    s.text(x + w / 2, y + (20 if detail else 22), label, 14, INK, 640, "middle")
    if detail:
        s.text(x + w / 2, y + 39, detail, 12, MUTED, 450, "middle")


def flow(s, d, role, start, arrow="right"):
    """Terminal arrows remain legible without motion."""
    c = COLORS[role]
    s.path(d, c, 1.4, extra='opacity=".6"')
    # One normalized traversal lasts a second within the six-second sequence.
    attr = fx("transmit", 6 - start)
    s.add(
        f'<path d="{d}" fill="none" stroke="{c}" stroke-width="4" stroke-linecap="round" pathLength="100" {attr}/>'
    )
    x, y = map(int, d.split("L")[-1].split())
    tip = {"right": "l-7 -4v8Z", "left": "l7 -4v8Z", "down": "l-4 -7h8Z", "up": "l-4 7h8Z"}[arrow]
    s.path(f"M{x} {y}" + tip, "none", 0, c)


def agent_loop(s, cn):
    plan, act, reflect = ("规划", "行动", "反思") if cn else ("Plan", "Act", "Reflect")
    evaluate, improve, verify = ("评测", "改进", "验证") if cn else ("Evaluate", "Improve", "Verify")
    rsi = "RSI · 自我改进" if cn else "RSI · Self-improvement"
    traces = "经验 / 轨迹" if cn else "Traces"
    policy = "更新策略 / Skills" if cn else "Policy / Skills"
    c = COLORS[AGENT]
    s.text(24, 23, "Agent Loop", 14, c, 650)
    s.text(259, 120, rsi, 14, c, 650, "middle")
    for i, (a, b) in enumerate(((plan, evaluate), (act, improve), (reflect, verify))):
        x = 24 + i * 174
        node(s, x, 36, 122, a, AGENT, phase=-i * 0.85)
        node(s, x, 132, 122, b, AGENT, phase=-2.55 - i * 0.85)
        if i < 2:
            for y, delay in ((53, 0), (149, 2.55)):
                flow(s, f"M{x + 122} {y}L{x + 174} {y}", AGENT, delay + i * 0.85)
    flow(s, "M434 36V10H125L125 36", AGENT, 1.7, "down")
    flow(s, "M434 70V95H85L85 132", AGENT, 1.7, "down")
    s.text(259, 86, traces, 12, MUTED, 500, "middle")
    flow(s, "M435 166V179H121L121 166", AGENT, 4.25, "up")
    flow(s, "M494 149H556V197H6V53L24 53", AGENT, 4.7)
    s.text(544, 185, policy, 12, MUTED, 500, "end")


def pd_handoff(s, cn):
    p_req, d_req = ("预填充请求", "解码请求") if cn else ("Prefill request", "Decode request")
    deploy = "独立部署 · 独立扩缩容" if cn else "Deploy & scale independently"
    scheduling = "GPU 调度 · 多租户" if cn else "GPU scheduling · Multi-tenancy"
    c = COLORS[CLOUD]
    s.text(24, 27, "Kubernetes", 14, c, 650)
    node(s, 218, 9, 144, "Router", CLOUD)
    for x, name, detail, req, start in (
        (38, "Prefill", "GPU pool", p_req, 0),
        (374, "Decode", "GPU pool", d_req, 1.25),
    ):
        mid = x + 84
        flow(s, f"M290 43V61H{mid}L{mid} 103", CLOUD, start, "down")
        s.text(mid + 12, 86, req, 12, MUTED)
        node(s, x, 103, 168, name, CLOUD, detail, -start - 0.9)
        for j in range(3):
            s.rect(x + 15 + j * 9, 131, 6, 14, c, 1, fx("meter", -start + j * 0.3))
    s.text(290, 117, "KV", 13, COLORS[CACHE], 700, "middle")
    flow(s, "M206 129L374 129", CACHE, 2.45)
    s.text(38, 186, deploy, 13, c, 600)
    s.text(542, 186, scheduling, 12, MUTED, 500, "end")


def cache_reuse(s, cn):
    interface = "KV 传输接口" if cn else "KV transfer interface"
    lookup, load, offload = ("命中查询", "加载", "卸载") if cn else ("Lookup", "Load", "Offload")
    read, write = ("读取", "回写") if cn else ("Read", "Write")
    store = "分层 KV 存储" if cn else "Tiered KV Store"
    c = COLORS[CACHE]
    s.text(24, 21, "vLLM", 14, c, 650)
    node(s, 24, 32, 126, "Scheduler", CACHE, "Prefix hit")
    node(s, 24, 121, 126, "Worker", CACHE, "L1 · HBM", -2.6)
    node(s, 229, 76, 130, "KV Connector", CACHE, interface, -0.8)
    flow(s, "M150 58H192V89L229 89", CACHE, 0)
    s.text(188, 47, lookup, 12, MUTED, 500, "middle")
    flow(s, "M229 113H177V131L150 131", CACHE, 1.9, "left")
    flow(s, "M150 161H293L293 128", CACHE, 3.35, "up")
    s.text(168, 105, load, 12, MUTED, 500, "middle")
    s.text(217, 177, offload, 12, MUTED, 500, "middle")
    s.rect(426, 24, 144, 151, c, 6, 'fill-opacity=".06"')
    s.text(498, 47, store, 14, c, 650, "middle")
    for i, (tier, en, zh) in enumerate(KV_TIERS[1:]):
        y = 78 + 36 * i
        s.text(437, y, tier, 12, c, 650)
        s.text(461, y, zh if cn else en, 12, INK, 500)
        s.track(f"M438 {y + 9}H558", c, i * 0.35)
    flow(s, "M426 90L359 90", CACHE, 0.95, "left")
    flow(s, "M359 115L426 115", CACHE, 4.35)
    s.text(393, 77, read, 12, MUTED, 500, "middle")
    s.text(393, 135, write, 12, MUTED, 500, "middle")


def architecture(content):
    """Each window groups the three modules owned by one layer."""
    s = Canvas(446)
    sea(s, 29)
    for i, role in enumerate((AGENT, CACHE, CLOUD)):
        name, level = content.labels[role]
        x = 17 + i * 286
        c = COLORS[role]
        s.rect(x + 4, 21, 268, 357, RULE, 4)
        s.rect(x, 17, 268, 357, "#fff", 4, f'stroke="{c}" stroke-width="1.5"')
        s.rect(x + 1, 18, 266, 34, c, 2, 'opacity=".13"')
        s.text(x + 12, 40, level, 12, c, 600, font=MONO)
        for k in range(3):
            s.rect(x + 221 + k * 13, 31, 7, 7, c, extra=fx("blink", 0.53 * k + 0.8 * i))
        s.title(x + 15, 89, name, 18)
        sprite(s, role, x + 237, 81, 0.41)
        s.track(f"M{x + 16} 113V347", c, i * 0.8, 5)
        for j, (heading, one, two) in enumerate(content.cells[role]):
            y = 136 + j * 85
            s.rect(x + 12, y - 10, 8, 8, c)
            s.text(x + 30, y, heading, 15, c, 650)
            s.text(x + 30, y + 23, one, 13, INK)
            s.text(x + 30, y + 43, two, 13, MUTED)
        if i < 2:
            s.track(f"M{x + 270} 194h14", c, i * 0.5, 4)

    return s


def capabilities(content):
    s = Canvas(692)
    sea(s, 22)
    cn = content.lang == "cn"
    for role, draw in enumerate((agent_loop, pd_handoff, cache_reuse)):
        y = 16 + role * 213
        name = content.labels[role][0]
        topic, summary = content.capabilities[role]
        c = COLORS[role]
        if role:
            s.path(f"M19 {y - 5}H860", RULE)
        sprite(s, role, 68, y + 52, 0.75)
        for j in range(3):
            s.track(f"M128 {y + 42 + j * 10}h{78 - j * 14}", c, j * 0.61 + role, 2)
        s.title(34, y + 113, name, 18.5)
        s.text(34, y + 138, topic, 14, c, 650)
        lines = [summary] if cn else re.split(r"(?<=\.) ", summary)
        for j, line in enumerate(lines):
            s.text(34, y + 160 + j * 19, line, 13, MUTED)
        s.rect(265, y + 10, 1, 178, RULE)
        with s.group(285, y):
            draw(s, cn)
    return s


def tech_rows(items):
    rows = [[]]
    used = 0
    for name in items:
        width = int(sum(14 if ord(ch) > 255 else 7.5 for ch in name)) + 26
        if used + width > 613:
            rows.append([])
            used = 0
        rows[-1].append((name, used, width))
        used += width
    return rows


def stack(content):
    groups = [(name, tech_rows(items)) for name, items in TECH_STACK[content.lang]]
    heights = [max(98, len(rows) * 35 + 35) for name, rows in groups]
    s = Canvas(sum(heights) + 16)
    y = 8
    for role, ((name, rows), h) in enumerate(zip(groups, heights)):
        c = COLORS[role]
        mid = y + h // 2
        sprite(s, role, 54, mid, 0.48)
        s.title(89, mid - 4, name, 16, color=c)
        for i in range(9):
            s.rect(89 + i * 11, mid + 6, 7, 15, c, extra=fx("meter", i * 0.2 + role * 0.3))
        if role:
            s.path(f"M20 {y}H858", RULE)
        s.path(f"M228 {y + 12}V{y + h - 12}", RULE)
        for j, row in enumerate(rows):
            cy = mid + round(35 * (j - (len(rows) - 1) / 2))
            for k, (label, offset, w) in enumerate(row):
                x = 245 + offset
                phase = 3.4 - (k * 0.37 + j * 0.73 + role * 0.59) % 3.4
                s.rect(x, cy - 14, w - 7, 28, "#fff", 3, f'stroke="{RULE}"')
                s.rect(x, cy - 14, w - 7, 28, c, 3, 'fill-opacity=".14" ' + fx("blink", phase, 3.4))
                s.text(x + (w - 7) / 2, cy + 5, label, 13, INK, 500, "middle")
            s.trace(f"M247 {cy + 16}h{sum(entry[2] for entry in row) - 12}", c, 1.2 * role + j * 0.33, 3.4, 2)
        y += h
    return s


def journey(content):
    s = Canvas(345)
    sea(s, 35)
    for i in range(7):
        puff(s, 40 + i * 130, 26 + (i % 2) * 26, 0.8)
    for role, focus in enumerate(content.focus):
        x = 154 + role * 286
        c = COLORS[role]
        sprite(s, role, x, 104, 1.34)
        s.track(f"M{x - 89} 174h178", c, role * 0.58, 3)
        sparkle(s, x + 83, 94, c, role * 0.7)
        s.title(x, 211, content.labels[role][0], 19, "middle", c)
        s.text(x, 238, focus, 14, INK, 600, "middle")
        s.text(x, 261, content.details[role], 13, MUTED, 500, "middle")
    return s


def footer(greeting):
    s = Canvas(144)
    s.title(31, 48, greeting, 21)
    s.text(31, 79, "blog.lei6393.com   ·   leo.stack@outlook.com", 15, MUTED, 500)
    sea(s, 29)
    puff(s, 578, 49, 0.91)
    puff(s, 783, 40, 0.74)
    return s


SECTIONS = {
    "atlas": architecture,
    "capabilities": capabilities,
    "stack": stack,
    "journey": journey,
}


def build():
    # Embed a compressed copy so the SVG also renders when used as a Markdown image.
    scene = check_output(["cwebp", "-quiet", "-q", "94", ASSETS / "scene.png", "-o", "-"])
    encoded = b64encode(scene).decode("ascii")
    for lang, filename in (("en", "README.md"), ("cn", "README_CN.md")):
        content = Profile(lang)
        doc = (ROOT / filename).read_text()
        descriptions = {
            section: text
            for text, section in re.findall(rf"!\[([^\]]+)\]\(\./assets/([a-z]+)-{lang}\.svg\)", doc)
        }
        figures = {"hero": cover(content, encoded)}
        figures.update({section: draw(content) for section, draw in SECTIONS.items()})
        figures["footer"] = footer(descriptions["footer"])
        for section, svg in figures.items():
            title = "Leo" if section == "hero" else TITLES[lang][section]
            svg.save(ASSETS / f"{section}-{lang}.svg", title, descriptions[section])


if __name__ == "__main__":
    build()
