#!/usr/bin/env python3
"""Render the active README sections in both languages, themes and layouts."""
from copy import deepcopy
from html import escape
from pathlib import Path
import re
import xml.etree.ElementTree as ET

from profile_content import COPY, KV_TIERS, UCM_PREFIX_CACHE, TITLES, CAPABILITY_DESCRIPTION, TECH_STACK, AGENT_DETAIL, CLOUD_DETAIL, INFERENCE_DETAIL
from profile_motion import apply_response_motion, add_wave_surfaces

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
REVIEW = ROOT / "readme-previews" / "cache-refresh"
NS = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", NS[1:-1])
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',Arial,sans-serif"
SECTIONS = ("atlas", "capabilities", "stack", "journey", "footer")


def wrap(value, width, size):
    def length(text):
        return sum(1 if ord(c) > 255 else .28 if c in " il.,·" else .85 if c in "MW@" else .58 for c in text) * size
    result, current = [], ""
    for word in re.findall(r"[A-Za-z0-9][A-Za-z0-9_./+&-]*|\s+|.", value):
        if current and length(current + word) > width:
            result.append(current.rstrip())
            current = word.lstrip()
        else:
            current += word
    if current.strip():
        result.append(current.rstrip())
    return result


def rounded(points, radius=8):
    """Keep each connector's complete orthogonal route explicit at its call site."""
    for a, b in zip(points, points[1:]):
        assert a != b and (a[0] == b[0] or a[1] == b[1]), points
    result = [f"M{points[0][0]} {points[0][1]}"]
    for previous, corner, following in zip(points, points[1:], points[2:]):
        before = abs(corner[0]-previous[0]) + abs(corner[1]-previous[1])
        after = abs(following[0]-corner[0]) + abs(following[1]-corner[1])
        r = min(radius, before/2, after/2)
        start = tuple(corner[i]-(corner[i]-previous[i])*r/before for i in (0, 1))
        end = tuple(corner[i]+(following[i]-corner[i])*r/after for i in (0, 1))
        result.append(f"L{start[0]:g} {start[1]:g}Q{corner[0]} {corner[1]} {end[0]:g} {end[1]:g}")
    result.append(f"L{points[-1][0]} {points[-1][1]}")
    return "".join(result)


class Figure:
    def __init__(self, section, lang, theme, mobile, height):
        self.section, self.lang, self.theme, self.mobile = section, lang, theme, mobile
        self.w, self.h = (360 if mobile else 880), height
        self.id = f"profile-{section}-{lang}-{theme}-{'mobile' if mobile else 'desktop'}"
        self.copy = COPY[lang]
        self.c = {
            "bg": "#0D1117", "paper": "#172131", "ink": "#EAF0F9", "muted": "#A6B4C8", "line": "#7E90A9", "border": "#35445A",
            "agent": "#AE9BEF", "cloud": "#85AFF0", "cache": "#6DC7AC",
            "agent-tint": "#24223B", "cloud-tint": "#1C2D43", "cache-tint": "#1A302E",
        } if theme == "dark" else {
            "bg": "#FFFFFF", "paper": "#F7F9FC", "ink": "#243047", "muted": "#5B6B82", "line": "#8291A6", "border": "#D5DEEB",
            "agent": "#6951BD", "cloud": "#3469B6", "cache": "#227F69",
            "agent-tint": "#F3F0FB", "cloud-tint": "#EDF3FC", "cache-tint": "#EEF7F3",
        }
        self.parts = []
        self.defs = []
        self.rect(0, 0, self.w, self.h, "bg")

    def col(self, key):
        return self.c.get(key, key)

    def add(self, value):
        self.parts.append(value)

    def rect(self, x, y, w, h, fill="none", stroke="none", radius=0, extra=""):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{self.col(fill)}" stroke="{self.col(stroke)}" {extra}/>')

    def text(self, x, y, value, size=14, weight=400, color="ink", anchor="start", width=None, leading=None):
        rows = wrap(value, width, size) if width else [value]
        line_height = leading or size + 7
        content = " ".join(f'<tspan x="{x}" dy="{0 if i == 0 else line_height}">{escape(row)}</tspan>' for i, row in enumerate(rows))
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{self.col(color)}" text-anchor="{anchor}">{content}</text>')
        return len(rows) * line_height

    def path(self, d, color="line", width=1.5, extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{self.col(color)}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')

    def dot(self, x, y, role, r=4):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.col(role)}"/>')

    def link(self, name, points, source, destination, color="line", dashed=False, phase=None):
        d = rounded(points)
        dash = 'stroke-dasharray="5 5"' if dashed else ""
        self.path(d, color, 1.3 if dashed else 1.6, f'id="{self.id}-edge-{name}" class="connector" data-from="{source}" data-to="{destination}" {dash} marker-end="url(#{self.id}-arrow)"')
        if phase is not None:
            self.path(d, "agent" if color == "line" else color, 2.6, f'class="flow" pathLength="100" style="animation-delay:{phase}s" aria-hidden="true"')

    def label(self, x, y, w, value):
        self.rect(x, y, w, 20, "bg", radius=3, extra='class="label-mask"')
        self.text(x+w/2, y+14, value, 12, color="muted", anchor="middle")

    def chip(self, x, y, w, text, role, size=12):
        self.rect(x, y, w, 26, role+"-tint", "border", 7)
        self.text(x+w/2, y+18, text, size, 500, role, "middle")

    def cell(self, key, x, y, w, h, title, body=(), role=None, size=14):
        self.add(f'<g class="node" id="{self.id}-{key}">')
        self.rect(x,y,w,h,role+'-tint' if role else 'bg','border',7)
        self.text(x+12,y+22,title,size,600,role or 'ink',width=w-24)
        at=y+42
        for value in body:
            at+=self.text(x+12,at,value,12,color='muted',width=w-24,leading=18)
        self.add('</g>')

    def finish(self, title, description):
        self.defs.append(f'<marker id="{self.id}-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1L7 4L1 7" fill="none" stroke="{self.c["line"]}" stroke-width="1.3"/></marker>')
        style='''
.flow{opacity:0;stroke-dasharray:12 88;stroke-dashoffset:100;animation:flow 6s linear infinite}
@keyframes flow{0%{opacity:0;stroke-dashoffset:100}3%{opacity:1}12%{opacity:1;stroke-dashoffset:0}16%,100%{opacity:0;stroke-dashoffset:0}}
.explore-float{animation:explore-float 3s ease-in-out infinite}
@keyframes explore-float{50%{transform:translateY(-3px)}}
.explore-node{transform-box:fill-box;transform-origin:center;animation:explore-node 3s ease-in-out infinite}
@keyframes explore-node{0%,100%{transform:scale(1);opacity:.7}35%{transform:scale(1.18);opacity:1}}
svg:target *{animation:none!important}@media print{*{animation:none!important}}
svg:target .explore-float,svg:target .explore-node{transform:none!important}
@media(prefers-reduced-motion:reduce){.explore-float,.explore-node{transform:none!important}}
@media print{.explore-float,.explore-node{transform:none!important}}
svg:target .flow{display:none}@media(prefers-reduced-motion:reduce){.flow{display:none}*{animation:none!important}}@media print{.flow{display:none}}
'''
        return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" id="{self.id}-static" role="img" aria-labelledby="{self.id}-title {self.id}-desc" font-family="{FONT}">
<title id="{self.id}-title">{escape(title)}</title><desc id="{self.id}-desc">{escape(description)}</desc>
<defs>{''.join(self.defs)}<style>{style}</style></defs>{''.join(self.parts)}</svg>\n'''


def atlas(s):
    cn = s.lang == 'cn'
    # These are architectural boundaries, not successive steps of one request.
    layers = [
        ('agent', 'AI 智能体' if cn else 'AI Agent', '应用层' if cn else 'APPLICATION', [
            ('智能体运行' if cn else 'Agent runtime', ['Agent Loop · Multi-agent', '规划 · 护栏 · 反思' if cn else 'Planning · Guardrails · Reflection']),
            ('工具与上下文' if cn else 'Tools & context', ['MCP · Skills', 'Memory · RAG · GraphRAG']),
            ('评测与自改进' if cn else 'Evaluation & improvement', ['Eval · Observability', 'RSI · 策略 / Skills' if cn else 'RSI · Policies / Skills']),
        ]),
        ('cache', '推理加速' if cn else 'Inference acceleration', '推理层' if cn else 'MODEL SERVING', [
            ('推理引擎' if cn else 'Inference engines', ['vLLM / SGLang', 'Scheduler · Model execution']),
            ('KV 接入' if cn else 'KV integration', ['vLLM KV Connector', '命中查询 · 加载 · 卸载' if cn else 'Lookup · Load · Offload']),
            ('分层缓存' if cn else 'Tiered KV cache', ['Prefix Cache · KV Offload', 'HBM · DRAM · SSD · Remote']),
        ]),
        ('cloud', '云原生 AI' if cn else 'Cloud Native AI', '基础设施层' if cn else 'INFRASTRUCTURE', [
            ('入口与路由' if cn else 'Gateway & routing', ['Gateway · Router', '多租户服务' if cn else 'Multi-tenant serving']),
            ('PD 工作负载' if cn else 'P/D workloads', ['Prefill pool · Decode pool', '独立部署与扩缩容' if cn else 'Independent deployment & scale']),
            ('计算与存储' if cn else 'Compute & storage', ['Kubernetes · GPU scheduling', 'Storage · Networking']),
        ]),
    ]
    for i, (role, title, label, cells) in enumerate(layers):
        x, y, w, h = (16, 16+i*354, 328, 330) if s.mobile else (16, 16+i*160, 848, 140)
        s.rect(x,y,w,h,role+'-tint','border',12,extra=f'class="layer" data-wave-role="{role}" data-wave-crest="{60 if s.mobile else 44}" data-wave-amplitude="4"')
        s.rect(x,y+22,3,24,role,radius=1)
        s.text(x+16,y+30,title,18,600,role)
        if s.mobile:
            s.text(x+16,y+52,label,11,color='muted')
        else:
            s.text(x+w-16,y+29,label,11,500,'muted','end')
        for j,(name,body) in enumerate(cells):
            cx,cy,cw = (x+16,y+68+j*84,w-32) if s.mobile else (x+16+j*272,y+52,256)
            s.cell(f'{role}-{j}',cx,cy,cw,72,name,body,size=13)
        # Short vertical joins express layer dependency without routing through modules.
        if i < 2:
            cx = s.w/2
            s.link(f'layer-{i}',[(cx,y+h),(cx,y+h+24 if s.mobile else y+h+20)],'','',role)


def agent_mechanism(s, x, y):
    cn = s.lang == 'cn'
    s.rect(x+20,y+170,232,120,'agent-tint','border',9,extra='data-wave-role="agent"')
    s.text(x+32,y+192,'Agent Loop',13,600,'agent')
    for cx, title in zip((48,136,224), ('规划','行动','反思') if cn else ('Plan','Act','Reflect')):
        s.text(x+cx,y+221,title,12,500,anchor='middle')
        s.dot(x+cx,y+238,'agent',4)
    s.link('plan-act',[(x+52,y+238),(x+132,y+238)],'plan','act','agent',phase=0)
    s.link('act-reflect',[(x+140,y+238),(x+220,y+238)],'act','reflect','agent',phase=1.5)
    s.link('reflect-plan',[(x+224,y+242),(x+224,y+268),(x+48,y+268),(x+48,y+242)],'reflect','plan','agent',phase=3)
    s.link('experience',[(x+136,y+290),(x+136,y+340)],'loop','rsi','agent',dashed=True,phase=4.5)
    s.label(x+146,y+305,80,'经验 / 轨迹' if cn else 'Traces')
    s.rect(x+20,y+340,232,158,'agent-tint','border',9,extra='data-wave-role="agent"')
    s.text(x+32,y+362,'RSI · 自我改进' if cn else 'RSI · Self-improvement',13,600,'agent')
    for key,xx,yy,ww,title in [('eval',32,384,76,'评测' if cn else 'Evaluate'),('improve',160,384,80,'改进' if cn else 'Improve'),('verify',100,450,76,'验证' if cn else 'Verify')]:
        s.add(f'<g class="node" id="{s.id}-{key}">')
        s.rect(x+xx,y+yy,ww,30,'bg','border',6)
        s.text(x+xx+ww/2,y+yy+20,title,12,500,anchor='middle');s.add('</g>')
    s.link('eval-improve',[(x+108,y+399),(x+160,y+399)],'eval','improve','agent',phase=6)
    s.link('improve-verify',[(x+200,y+414),(x+200,y+432),(x+138,y+432),(x+138,y+450)],'improve','verify','agent',phase=7.5)
    s.link('verify-eval',[(x+100,y+465),(x+70,y+465),(x+70,y+414)],'verify','eval','agent',dashed=True)
    s.link('update-policy',[(x+138,y+480),(x+138,y+520),(x+8,y+520),(x+8,y+254),(x+20,y+254)],'verify','loop','agent',phase=9)
    s.label(x+30,y+510,100,'更新策略 / Skills' if cn else 'Policy / Skills')


def cloud_mechanism(s, x, y):
    cn = s.lang == 'cn'
    s.rect(x+12,y+170,248,350,'cloud-tint','border',9,extra='data-wave-role="cloud"')
    s.text(x+28,y+192,'Kubernetes',13,600,'cloud')
    s.cell('router',x+64,y+216,144,36,'Router',size=13)
    for key,px,label in [('prefill',24,'Prefill'),('decode',152,'Decode')]:
        s.add(f'<g class="node" id="{s.id}-{key}">')
        s.rect(x+px,y+322,96,114,'bg','border',8)
        s.text(x+px+48,y+346,label,14,600,'cloud','middle')
        s.text(x+px+48,y+366,'GPU pool',11,color='muted',anchor='middle')
        for dx in (20,54):
            s.rect(x+px+dx,y+384,22,22,'cloud-tint','border',4)
            s.rect(x+px+dx+6,y+390,10,10,'none','cloud',2)
        s.add('</g>')
    s.link('route-prefill',[(x+100,y+252),(x+100,y+280),(x+72,y+280),(x+72,y+322)],'router','prefill','cloud',phase=0)
    s.link('route-decode',[(x+172,y+252),(x+172,y+280),(x+200,y+280),(x+200,y+322)],'router','decode','cloud',phase=2)
    s.label(x+22,y+288,100,'预填充请求' if cn else 'Prefill request')
    s.label(x+148,y+288,102,'解码请求' if cn else 'Decode request')
    s.link('kv-handoff',[(x+120,y+392),(x+152,y+392)],'prefill','decode','cache',phase=4)
    s.text(x+136,y+381,'KV',10,600,'cache','middle')
    s.text(x+136,y+470,'独立部署 · 独立扩缩容' if cn else 'Deploy & scale independently',12,500,'cloud','middle')
    s.text(x+136,y+496,'GPU 调度 · 多租户' if cn else 'GPU scheduling · Multi-tenancy',11,color='muted',anchor='middle')


def cache_mechanism(s, x, y):
    cn = s.lang == 'cn'
    # L1 is owned by the inference worker. The connector exposes separate
    # scheduler lookup and worker load/save callbacks, not one shared service.
    s.rect(x+20,y+170,232,122,'cache-tint','border',9,extra='data-wave-role="cache"')
    s.text(x+32,y+192,'vLLM',13,600,'cache')
    s.cell('scheduler',x+32,y+208,96,64,'Scheduler',['Prefix hit'],size=12)
    s.cell('worker',x+144,y+208,96,64,'Worker',['L1 · HBM'],size=12)
    s.cell('connector',x+32,y+350,208,58,'KV Connector',['KV 传输接口' if cn else 'KV transfer interface'],role='cache',size=14)
    s.link('lookup',[(x+64,y+272),(x+64,y+350)],'scheduler','connector','line',dashed=True,phase=0)
    s.label(x+24,y+304,76,'命中查询' if cn else 'Lookup')
    s.link('load-worker',[(x+164,y+350),(x+164,y+272)],'connector','worker','cache',phase=4)
    s.link('offload-worker',[(x+220,y+272),(x+220,y+350)],'worker','connector','cache',phase=7)
    s.label(x+136,y+304,56,'加载' if cn else 'Load')
    s.label(x+194,y+304,64,'卸载' if cn else 'Offload')
    s.link('load-store',[(x+100,y+458),(x+100,y+408)],'store','connector','cache',phase=2)
    s.link('save-store',[(x+180,y+408),(x+180,y+458)],'connector','store','cache',phase=9)
    s.label(x+54,y+422,40,'读取' if cn else 'Read')
    s.label(x+190,y+422,48,'回写' if cn else 'Write')
    s.add(f'<g class="node" id="{s.id}-store">')
    s.rect(x+32,y+458,208,100,'cache-tint','border',9,extra='data-wave-role="cache" data-wave-depth="7" data-wave-amplitude="3"')
    s.text(x+44,y+480,'分层 KV 存储' if cn else 'Tiered KV Store',13,600,'cache')
    for j,(tier,en,zh) in enumerate(KV_TIERS[1:]):
        s.text(x+44,y+502+j*20,tier,11,600,'cache')
        s.text(x+78,y+502+j*20,zh if cn else en,12)
    s.add('</g>')


def capabilities(s):
    cn=s.lang=='cn'
    names=('AI 智能体','云原生 AI','推理加速') if cn else ('AI Agent','Cloud Native AI','Inference acceleration')
    subtitles=('Agent Loop · RSI','Prefill / Decode','vLLM KV Connector')
    details=('任务内循环，经验驱动策略改进。','分离预填充与解码，按需扩缩容。','卸载与加载 KV，复用已有计算。') if cn else ('Task loops. Experience-driven improvement.','Separate prefill and decode. Scale each pool.','Offload and reload KV. Reuse past computation.')
    for i,(role,draw) in enumerate(zip(('agent','cloud','cache'),(agent_mechanism,cloud_mechanism,cache_mechanism))):
        x,y,w,h=(24,12+i*596,312,580) if s.mobile else (8+i*296,12,272,580)
        s.rect(x,y,w,h,'bg','border',14)
        s.rect(x+20,y+24,24,3,role,radius=1)
        s.text(x+20,y+60,names[i],18,600,width=w-40)
        s.text(x+20,y+86,subtitles[i],12,color=role)
        s.text(x+20,y+118,details[i],13,color='muted',width=w-40,leading=20)
        draw(s,x+(w-272)/2,y)


def stack_layout(lang, mobile):
    """One chip layout owns wrapping and figure height for all three categories."""
    groups=[]
    y=24
    for title,role,items in TECH_STACK[lang]:
        start=24 if mobile else 212
        xx,yy=start,y+42 if mobile else y
        chips=[]
        for item in items:
            width=max(48,round(sum(12 if ord(c)>255 else 7 for c in item)+24))
            if xx+width>(336 if mobile else 856):
                xx=start;yy+=36
            chips.append((xx,yy,width,item))
            xx+=width+8
        groups.append((title,role,y,chips))
        y=yy+70
    return groups,y-20


def stack(s):
    groups,_=stack_layout(s.lang,s.mobile)
    for i,(title,role,y,chips) in enumerate(groups):
        s.dot(24,y+14,role,4)
        s.text(40,y+19,title,15,600)
        for xx,yy,width,item in chips:s.chip(xx,yy,width,item,role)
        s.rect(24,chips[-1][1]+32,s.w-48,12,extra=f'data-wave-role="{role}" data-wave-depth="5" data-wave-amplitude="2"')


def exploration_symbol(s,cx,cy,role):
    """Three domain symbols share a visual scale without suggesting a time sequence."""
    s.add(f'<g transform="translate({cx} {cy})">')
    s.add(f'<ellipse cx="0" cy="52" rx="62" ry="8" fill="{s.col(role)}" opacity=".06"/>')
    if role=='agent':
        s.add(f'<circle r="40" fill="{s.col("agent-tint")}" stroke="{s.col(role)}" stroke-opacity=".22"/>')
        s.rect(-18,-14,36,28,'bg','agent',8)
        s.path('M0 -14V-22','agent',1.5)
        s.dot(-6,-2,'agent',2);s.dot(6,-2,'agent',2)
        for i,(x,y) in enumerate(((0,-40),(35,20),(-35,20))):
            s.add(f'<g class="explore-node" style="animation-delay:{-i*.6}s">')
            s.add(f'<circle cx="{x}" cy="{y}" r="9" fill="{s.col("bg")}" stroke="{s.col(role)}" stroke-width="1.5"/>')
            s.dot(x,y,role,3);s.add('</g>')
    elif role=='cloud':
        for i,(x,y,label) in enumerate(((-32,-6,'P'),(32,8,'D'))):
            s.add(f'<g transform="translate({x} {y})"><g class="explore-float" style="animation-delay:{-i*1.2}s">')
            s.add(f'<path d="M-28 0L0 14 28 0V13L0 27-28 13Z" fill="{s.col(role)}" fill-opacity=".18" stroke="{s.col(role)}" stroke-opacity=".4"/>')
            s.add(f'<path d="M-28 0L0-14 28 0 0 14Z" fill="{s.col("cloud-tint")}" stroke="{s.col(role)}" stroke-opacity=".7"/>')
            s.text(0,5,label,14,600,role,'middle');s.add('</g></g>')
    else:
        for i in range(4):
            x=(i-1.5)*6;y=30-i*16
            s.add(f'<g transform="translate({x} {y})"><g class="explore-float" style="animation-delay:{-i*.45}s">')
            s.add(f'<path d="M-46 0L0 20 46 0V7L0 27-46 7Z" fill="{s.col(role)}" fill-opacity=".16" stroke="{s.col(role)}" stroke-opacity=".28"/>')
            s.add(f'<path d="M-46 0L0-20 46 0 0 20Z" fill="{s.col("cache-tint")}" stroke="{s.col(role)}" stroke-opacity=".6"/>')
            if i==3:s.text(0,5,'KV',14,600,role,'middle')
            s.add('</g></g>')
    s.add('</g>')


def journey(s):
    cn=s.lang=='cn'
    tracks=[
        ('AI 智能体' if cn else 'AI Agent',AGENT_DETAIL[s.lang],'agent','编排与自我改进' if cn else 'Orchestration & self-improvement'),
        ('云原生 AI' if cn else 'Cloud Native AI',CLOUD_DETAIL[s.lang],'cloud','分离部署与资源调度' if cn else 'P/D deployment & scheduling'),
        ('推理加速' if cn else 'Inference acceleration',INFERENCE_DETAIL[s.lang],'cache','分层卸载与缓存复用' if cn else 'KV offload & cache reuse'),
    ]
    for i,(title,detail,role,focus) in enumerate(tracks):
        x,y,w=(16,12+i*252,328) if s.mobile else (16+i*288,16,272)
        center=x+w/2
        s.text(center,y+28,title,18,600,role,'middle')
        exploration_symbol(s,center,y+(92 if s.mobile else 100),role)
        s.text(center,y+(164 if s.mobile else 178),focus,13,500,anchor='middle',width=w-24,leading=19)
        s.text(center,y+(202 if s.mobile else 222),detail,12,color='muted',anchor='middle',width=w-24)
        s.rect(x,y+(218 if s.mobile else 240),w,22,extra=f'data-wave-role="{role}" data-wave-depth="9" data-wave-amplitude="4"')


def footer(s):
    s.rect(0,0,s.w,s.h,'paper',radius=18,extra='data-wave-role="cloud" data-wave-depth="18"')
    if s.mobile:
        used=s.text(24,48,s.copy['footer'],20,500,width=312,leading=30)
        s.text(24,48+used+24,'blog.lei6393.com',14,color='muted')
        s.text(24,48+used+52,'leo.stack@outlook.com',14,color='muted')
    else:
        s.text(40,48,s.copy['footer'],20,500)
        s.text(40,84,'blog.lei6393.com · leo.stack@outlook.com',14,color='muted')
        for i,role in enumerate(('agent','cloud','cache')):s.dot(776+i*24,56,role,4)


DRAW=dict(zip(SECTIONS,(atlas,capabilities,stack,journey,footer)))
HEIGHTS={'atlas':(488,1060),'capabilities':(604,1796),'stack':(320,594),'journey':(300,768),'footer':(116,204)}


def adaptive(section,lang):
    base=ASSETS/f'profile-{section}-{lang}'
    light=ET.parse(str(base)+'-light-mobile.svg').getroot()
    dark=ET.parse(str(base)+'-dark-mobile.svg').getroot()
    root=ET.Element(NS+'svg',dict(light.attrib));root.set('id',f'profile-{section}-{lang}-mobile-static')
    root.extend(deepcopy(light.find(NS+tag)) for tag in ('title','desc'))
    defs=ET.SubElement(root,NS+'defs')
    for theme,original in (('light',light),('dark',dark)):
        for node in original.find(NS+'defs'):
            if theme=='dark' and node.tag==NS+'style':continue
            defs.append(deepcopy(node))
        group=ET.SubElement(root,NS+'g',{'class':f'theme-{theme}'})
        for node in original:
            if node.tag not in (NS+'title',NS+'desc',NS+'defs'):group.append(deepcopy(node))
    style=ET.SubElement(defs,NS+'style')
    style.text='.theme-dark{display:none}@media(prefers-color-scheme:dark){.theme-light{display:none}.theme-dark{display:inline}}'
    Path(str(base)+'-mobile.svg').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='unicode')+'\n')


def update_readme(lang):
    path=ROOT/('README_CN.md' if lang=='cn' else 'README.md')
    source=path.read_text();matches=list(re.finditer(r'<picture>.*?</picture>',source,re.S))
    assert len(matches)==6
    for section,match in reversed(list(zip(SECTIONS,matches[1:]))):
        alt={'footer':COPY[lang]['footer'],'capabilities':CAPABILITY_DESCRIPTION[lang],'atlas':COPY[lang]['outro']}.get(section,TITLES[lang][section])
        prefix=f'./assets/profile-{section}-{lang}'
        block=f'''<picture>
  <source media="(max-width: 767px)" srcset="{prefix}-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="{prefix}-dark-desktop.svg">
  <source media="(prefers-color-scheme: light)" srcset="{prefix}-light-desktop.svg">
  <img src="{prefix}-light-desktop.svg" width="880" alt="{escape(alt,quote=True)}">
</picture>'''
        source=source[:match.start()]+block+source[match.end():]
    paragraphs=iter((COPY[lang]['intro'],COPY[lang]['outro']))
    source=re.sub(r'<p><sub>.*?</sub></p>',lambda _:f'<p><sub>{next(paragraphs)}</sub></p>',source,flags=re.S)
    for old,new in [('智能体如何运行','系统架构'),('How my agents run','System architecture'),('成长轨迹','并行探索'),('Journey','Parallel tracks')]:
        source=source.replace(' '+old+'</h2>',' '+new+'</h2>')
    path.write_text(source)


def build():
    for section,draw in DRAW.items():
        for lang in ('en','cn'):
            for theme in ('light','dark'):
                for mobile in (False,True):
                    height=stack_layout(lang,mobile)[1] if section=='stack' else HEIGHTS[section][mobile]
                    s=Figure(section,lang,theme,mobile,height);draw(s)
                    descriptions={'atlas':COPY[lang]['outro'],'capabilities':CAPABILITY_DESCRIPTION[lang],
                                  'stack':' · '.join(title for title,_,_ in TECH_STACK[lang]),
                                  'journey':'AI 智能体、云原生 AI 与推理加速并行推进。' if lang=='cn' else 'Parallel work on AI agents, cloud-native AI and inference acceleration.',
                                  'footer':COPY[lang]['footer']}
                    desc=descriptions[section]
                    result=s.finish(TITLES[lang][section],desc)
                    root=ET.fromstring(result)
                    if section=='capabilities':
                        apply_response_motion(root,section,theme)
                    add_wave_surfaces(root,theme)
                    result='<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='unicode')+'\n'
                    (ASSETS/f"profile-{section}-{lang}-{theme}-{'mobile' if mobile else 'desktop'}.svg").write_text(result)
            adaptive(section,lang)
    for lang in ('en','cn'):update_readme(lang)
    REVIEW.mkdir(parents=True,exist_ok=True)
    (REVIEW/'README.md').write_text(f'''# 三层架构与核心机制

[中文 README](../../README_CN.md) · [English README](../../README.md)

保留已选定的 01「轨道标识」构图，首屏与核心能力采用加快后的 03「模块响应」动效，主要响应周期为 6 秒；系统架构、首屏面板、能力区和页尾加入浅色波浪。总图分为智能体应用、推理服务、云原生基础设施三层，每层再按职责划分组件；层间箭头表示依赖关系。

- AI 智能体：任务内的 Agent Loop；RSI 按 Recursive Self-Improvement 表达，用“评测 → 改进 → 验证”的循环更新策略与 Skills。这里展示能力方向，不声称已实现无人监督的自我修改系统。
- 云原生 AI：Kubernetes 内独立部署的 Prefill / Decode 池。Router 分发两类请求，P → D 箭头表示逻辑 KV 交接，具体传输可以是 P2P 或共享存储。
- 推理加速：vLLM Scheduler 查询命中，Worker 经 KV Connector 加载、卸载 KV；L1 HBM 在引擎内，L2 DRAM、L3 本地 SSD、L4 远端存储位于外部存储侧。Connector 是 Scheduler / Worker 两侧接口角色的合并示意，不是共享进程。图中只表达技术机制，不标注具体缓存项目。
- 技术栈：全部使用同一种标签样式和换行规则，保留原有技术名称，增加本轮重点。
- 并行探索：智能体循环、P/D 双实例和四层 KV 堆叠并列呈现，底部波面持续流动；三个方向没有先后顺序，也不使用进度条或阶段终点。

L1–L4 是本图按介质做的层级标记，不是 GPU 硬件缓存编号，也不表示每次请求依次访问四层。图中不添加性能数值。

## 图形预览

![三层架构波浪](architecture.gif)
![核心能力动效](capabilities.gif)
![并行探索](parallel-tracks.gif)

## 技术依据

- [UCM Prefix Cache]({UCM_PREFIX_CACHE})：HBM、DRAM、本地 SSD、远端存储四类介质。
- [UCM Pipeline Store](https://ucm.readthedocs.io/en/latest/user-guide/prefix-cache/pipeline_store.html)：Cache / Posix 的分层存储与转移。
- [UCM 分布式 PD](https://ucm.readthedocs.io/en/latest/user-guide/pd-disaggregation/distributed_pd.html) 与 [集中式 PD](https://ucm.readthedocs.io/en/latest/user-guide/pd-disaggregation/centralized_pd.html)：区分直接交接和经共享存储交接。
- [vLLM Disaggregated Prefill](https://docs.vllm.ai/en/latest/features/disagg_prefill/) 与 [KVConnectorBase_V1](https://docs.vllm.ai/en/stable/api/vllm/distributed/kv_transfer/kv_connector/v1/base/)：独立 P/D 实例与 Connector 的加载、保存回调。
- 本地 UCM 参考版本：`01fddafa`，`ucm/integration/vllm/ucm_connector.py`。

## 再生成

运行 `python3 scripts/render-profile-sections.py` 更新正文 SVG 和根目录 README。首屏文案共用 `scripts/profile_content.py`，使用轨道生成脚本更新。最终 README 以真实图片加载自包含 SVG；手机选择独立窄屏画布，浅色／深色跟随图片父级主题，减少动态效果时关闭动画。
''')
    print('Rendered five bilingual, theme-aware README sections; updated the root READMEs.')


if __name__=='__main__':build()
