#!/usr/bin/env python3
"""Five SVG content studies for the profile README, using CSS-only orbital motion."""
from html import escape
from copy import deepcopy
import math
from pathlib import Path
import re
import xml.etree.ElementTree as ET
from profile_content import INFERENCE_DETAIL, AGENT_DETAIL, CLOUD_DETAIL
from profile_motion import apply_response_motion, add_wave_surfaces

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "readme-previews" / "orbits"
NS = "{http://www.w3.org/2000/svg}"
ET.register_namespace("", NS[1:-1])
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI','PingFang SC','Microsoft YaHei',Arial,sans-serif"
NAMES = {
    "01-identity": ("轨道标识", "保留 Leo 周围的行星；云原生 AI 承载推理服务，推理服务支撑智能体应用，形成自下而上的三层结构。"),
    "02-gravity": ("引力中心", "三条轨道围绕同一个生产系统运行，突出整体协同。"),
    "03-worlds": ("能力星系", "用三颗行星分别呈现云原生、推理、智能体及其关键机制。"),
    "04-work": ("作品星座", "让 Bison 和两本 Cookbook 成为视觉主体，以作品支撑个人定位。"),
    "05-system": ("架构星图", "沿请求路径表达编排、工具、记忆、推理与观测，行星承担具体组件职责。"),
}
EN = {
    "01-identity": ("Identity orbit", "Leo's orbital signature with three layers: Cloud Native AI provides the infrastructure, Inference the model-serving layer, and AI Agent the application layer."),
    "02-gravity": ("A shared center", "Three capability orbits around an AI system built for production."),
    "03-worlds": ("Three capability worlds", "Cloud Native AI, Inference and AI Agent, with the mechanisms supporting each capability."),
    "04-work": ("A constellation of work", "Bison and two engineering cookbooks support Leo's work in AI infrastructure."),
    "05-system": ("An orbital architecture", "User tasks pass through orchestration, tools and memory to inference. Evaluation receives traces and provides feedback, with Cloud Native AI as the platform."),
}


def copy_for(lang):
    suffix = "-cn" if lang == "cn" else ""
    texts = lambda name: ["".join(t.itertext()) for t in ET.parse(ROOT / "assets" / f"{name}{suffix}-light.svg").iter(NS+"text")]
    h, a = texts("hero-rich"), texts("atlas")
    return {
        "name": h[0], "tagline": h[1], "agent": h[2], "cloud": h[3], "inference": h[4],
        "builder": h[5], "author": h[6], "caption": h[10],
        "agent_detail": AGENT_DETAIL[lang], "cloud_detail": CLOUD_DETAIL[lang], "inference_detail": INFERENCE_DETAIL[lang],
        "eval": a[0], "feedback": a[1], "traces": a[2], "user": a[3], "orchestrator": a[4],
        "planner": a[6], "critic": a[7], "guardrails": a[8],
        "tools": a[9], "tools_detail": a[10], "memory": a[11], "memory_detail": a[12],
        "inference_node": a[13], "cloud_node": a[15], "k8s": a[16], "gpu": a[17], "tenants": a[18],
    }


def mix(a, b, weight):
    channels = lambda c: [int(c[i:i+2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x*(1-weight)+y*weight):02x}" for x, y in zip(channels(a), channels(b)))


def lines(text, width, size):
    def measure(value):
        return sum(1 if ord(c)>255 else .28 if c in " il.,·" else .85 if c in "MW@" else .60 if c.isupper() else .54 for c in value)*size
    result, line = [], ""
    for word in re.findall(r"[A-Za-z0-9][A-Za-z0-9_./+&-]*|\s+|.", text):
        if line and measure(line+word)>width:
            result.append(line.rstrip());line=word.lstrip()
        else:
            line+=word
    if line.strip():result.append(line.rstrip())
    return result


def arc(radius, start, end):
    p = lambda angle: (radius*math.cos(math.radians(angle)), radius*math.sin(math.radians(angle)))
    a,b=p(start),p(end)
    return f"M{a[0]:.3f} {a[1]:.3f}A{radius} {radius} 0 0 1 {b[0]:.3f} {b[1]:.3f}"


class SVG:
    def __init__(self, study, lang, theme, mobile, height):
        self.study,self.lang,self.theme,self.mobile=study,lang,theme,mobile
        self.w,self.h=(360 if mobile else 880),height
        self.id=f"orbit-{study}-{lang}-{theme}-{'mobile' if mobile else 'desktop'}"
        self.copy=copy_for(lang)
        self.c={"bg":"#0F1828","paper":"#162338","ink":"#EDF2FF","muted":"#A5B6D0","rule":"#3A4C69","agent":"#A68AF4","cloud":"#679FEF","inference":"#58C6AD"} if theme=="dark" else {"bg":"#F6F8FC","paper":"#FFFFFF","ink":"#202C40","muted":"#5F708A","rule":"#CCD8EA","agent":"#765AD6","cloud":"#387BD5","inference":"#209780"}
        self.defs=[];self.parts=[];self.n=0
        self.defs.append(f'<clipPath id="{self.id}-frame"><rect width="{self.w}" height="{self.h}" rx="22"/></clipPath>')
        for role in ("agent","cloud","inference"):
            color=self.c[role]
            self.defs.append(f'<radialGradient id="{self.id}-{role}-sphere" cx="28%" cy="24%" r="80%"><stop stop-color="{mix(color,"#FFFFFF",.76)}"/><stop offset=".30" stop-color="{mix(color,"#FFFFFF",.26)}"/><stop offset=".7" stop-color="{color}"/><stop offset="1" stop-color="{mix(color,"#0A1735",.7)}"/></radialGradient>')
            self.defs.append(f'<radialGradient id="{self.id}-{role}-halo"><stop stop-color="{color}" stop-opacity=".28"/><stop offset="1" stop-color="{color}" stop-opacity="0"/></radialGradient>')
        self.add(f'<g clip-path="url(#{self.id}-frame)">')
        self.rect(0,0,self.w,self.h,"bg")

    def color(self,value):return self.c.get(value,value)
    def add(self,value):self.parts.append(value)
    def rect(self,x,y,w,h,fill="none",stroke="none",radius=0,extra=""):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{self.color(fill)}" stroke="{self.color(stroke)}" {extra}/>')
    def circle(self,x,y,r,fill,extra=""):
        self.add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{self.color(fill)}" {extra}/>')
    def path(self,d,color="rule",width=1,extra=""):
        self.add(f'<path d="{d}" fill="none" stroke="{self.color(color)}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round" {extra}/>')
    def text(self,x,y,text,size=14,weight=400,color="ink",anchor="start",width=None,leading=None):
        rows=lines(text,width,size) if width else [text]
        spans="".join(f'<tspan x="{x}" dy="{0 if i==0 else (leading or size+7)}">{escape(t)}</tspan>' for i,t in enumerate(rows))
        self.add(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{self.color(color)}" text-anchor="{anchor}">{spans}</text>')
        return len(rows)*(leading or size+7)

    def glyph(self,x,y,role,r=12,color="#FFFFFF"):
        self.add(f'<g transform="translate({x} {y}) scale({r/12})" aria-hidden="true">')
        d={"agent":"M-9-6H9L0 9Z M0 9V-2", "cloud":"M-10-3L0-8 10-3 0 2Z M-10 3L0 8 10 3", "inference":"M-11 3H-6L-2-8 3 9 7-2H12", "tools":"M-8-7L-12 0-8 7 M8-7L12 0 8 7 M3-9L-3 9", "memory":"M-9-6C-9-11 9-11 9-6V7C9 12-9 12-9 7Z M-9-6C-9-1 9-1 9-6 M-9 1C-9 6 9 6 9 1", "user":"M-7-9H4L10-3V10H-7Z M4-9V-3H10 M-3 2H6 M-3 6H3", "eval":"M-11 5L-5-2 0 3 7-9 M-11 10H11"}[role]
        self.path(d,color,1.6)
        if role=="agent":
            for dx,dy in ((-9,-6),(9,-6),(0,9)):self.circle(dx,dy,2.5,color)
        self.add('</g>')

    def sphere(self,x,y,r,role="cloud",glyph=None,glow=True):
        self.n+=1;clip=f"{self.id}-sphere-{self.n}"
        self.defs.append(f'<clipPath id="{clip}"><circle r="{r}"/></clipPath>')
        self.add(f'<g transform="translate({x} {y})">')
        if glow:self.circle(0,0,r*1.72,f"url(#{self.id}-{role}-halo)",extra='class="aura" aria-hidden="true"')
        self.circle(0,0,r,f"url(#{self.id}-{role}-sphere)")
        self.add(f'<g clip-path="url(#{clip})" aria-hidden="true"><g class="texture" opacity=".24" stroke="#FFFFFF" stroke-width=".8" fill="none">')
        self.add(f'<ellipse rx="{r*.48}" ry="{r}"/><ellipse rx="{r*.86}" ry="{r}"/><ellipse rx="{r}" ry="{r*.32}"/>')
        self.path(f"M{-r} {-r*.28}Q0 {-r*.55} {r} {-r*.28} M{-r} {r*.28}Q0 {r*.55} {r} {r*.28}","#FFFFFF",.8)
        self.add('</g></g>')
        self.circle(0,0,r,"none",extra='stroke="#FFFFFF" stroke-opacity=".28" stroke-width="1"')
        if glyph:self.glyph(0,0,glyph,max(10,r*.3))
        self.add('</g>')

    def orbit(self,x,y,rx,ry,angle,role,period=12,start=0,moon=5,half="full",reverse=False):
        """Tilt an orbit, then counter-transform its moon so it stays round and lit from one direction."""
        self.n+=1;clip=f"{self.id}-orbit-{self.n}"
        scale=ry/rx;end=start+(-360 if reverse else 360)
        self.add(f'<g transform="translate({x} {y}) rotate({angle})" aria-hidden="true" style="--start:{start}deg;--end:{end}deg;--period:{period}s">')
        if half!="full":
            clip_y=0 if half=="front" else -ry-24
            self.defs.append(f'<clipPath id="{clip}"><rect x="{-rx-24}" y="{clip_y}" width="{2*rx+48}" height="{ry+24}"/></clipPath>')
            self.add(f'<g clip-path="url(#{clip})">')
        self.add(f'<g transform="scale(1 {scale})">')
        self.add(f'<circle r="{rx}" fill="none" stroke="{self.color(role)}" stroke-opacity="{.40 if half=="front" else .22}" stroke-width="1" vector-effect="non-scaling-stroke"/>')
        self.add('<g class="orbit-spin">')
        for i,(a,b) in enumerate(((-52,-36),(-35,-20),(-19,-5))):
            self.path(arc(rx,a,b),role,1.8,extra=f'opacity="{.12+i*.16}" vector-effect="non-scaling-stroke"')
        self.add(f'<g transform="translate({rx} 0)"><g class="counter-spin"><g transform="scale(1 {1/scale}) rotate({-angle})" class="moon">')
        self.circle(0,0,moon*2.8,f"url(#{self.id}-{role}-halo)")
        self.circle(0,0,moon,f"url(#{self.id}-{role}-sphere)",extra='stroke="#FFFFFF" stroke-opacity=".42" stroke-width=".6"')
        self.add('</g></g></g></g></g>')
        if half!="full":self.add('</g>')
        self.add('</g>')

    def planet_system(self,x,y,r,orbits,role="cloud",glyph=None):
        for spec in orbits:self.orbit(x,y,**spec,half="back")
        self.sphere(x,y,r,role,glyph)
        for spec in orbits:self.orbit(x,y,**spec,half="front")

    def name_orbits(self,x,y):
        self.circle(x,y,46,"cloud",extra='fill-opacity=".055"')
        for rx,ry,angle,role,period,start in [(112,102,-12,"cloud",6,220),(82,76,24,"agent",3,20),(56,54,0,"inference",2,135)]:
            self.orbit(x,y,rx,ry,angle,role,period,start,4.2,reverse=role=="agent")

    def legend(self,x,y,size=13):
        for offset,role in ((0,"agent"),(96,"cloud"),(218,"inference")):
            self.circle(x+offset+3,y-4,3,role)
            self.text(x+offset+13,y,self.copy[role],size,color="muted")

    def badge(self,x,y,w,text,book=False,size=12):
        self.rect(x,y,w,30,"paper","rule",9)
        if book:self.path(f"M{x+12} {y+10}q4-3 8 0 4-3 8 0v12q-4-3-8 0-4-3-8 0z M{x+20} {y+10}v12","muted",1.3)
        else:self.path(f"M{x+18} {y+8}l6 3v8l-6 3-6-3v-8z M{x+12} {y+11}l6 3 6-3 M{x+18} {y+14}v8","muted",1.3)
        self.text(x+36,y+20,text,size,color="muted")

    def proofs(self,x,y,mobile=None):
        mobile=self.mobile if mobile is None else mobile
        self.badge(x,y,312 if mobile else 140,self.copy['builder'],size=14 if mobile else 12)
        self.badge(x if mobile else x+152,y+40 if mobile else y,312 if mobile else 234,self.copy['author'],True,14 if mobile else 12)

    def beam(self,d,color,phase=0):
        self.path(d,"rule",1.2,extra=f'marker-end="url(#{self.id}-arrow)"')
        self.path(d,color,2.8,extra=f'class="request" pathLength="100" style="animation-delay:{phase}s" aria-hidden="true"')

    def finish(self,description):
        self.add('</g>')
        self.defs.append(f'<marker id="{self.id}-arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1L7 4 1 7" fill="none" stroke="{self.c["muted"]}" stroke-width="1.2"/></marker>')
        css='''
.orbit-spin,.counter-spin,.texture,.aura{transform-origin:0px 0px;transform-box:view-box}
.orbit-spin{transform:rotate(var(--start));animation:orbit var(--period) linear infinite}
.counter-spin{transform:rotate(calc(0deg - var(--start)));animation:counter var(--period) linear infinite}
@keyframes orbit{from{transform:rotate(var(--start))}to{transform:rotate(var(--end))}}
@keyframes counter{from{transform:rotate(calc(0deg - var(--start)))}to{transform:rotate(calc(0deg - var(--end)))}}
.texture{animation:texture 24s linear infinite}@keyframes texture{to{transform:rotate(360deg)}}
.aura{animation:aura 6s ease-in-out infinite}@keyframes aura{0%,100%{opacity:.7;transform:scale(1)}50%{opacity:1;transform:scale(1.08)}}
.layer-signal{opacity:.35;animation:layer 12s ease-in-out infinite;animation-delay:var(--delay)}@keyframes layer{0%,22%,100%{opacity:.35}8%,16%{opacity:1}}
.request{opacity:0;stroke-dasharray:12 88;stroke-dashoffset:100;animation:request 12s linear infinite}@keyframes request{0%{opacity:0;stroke-dashoffset:100}3%{opacity:1}12%{opacity:1;stroke-dashoffset:0}16%,100%{opacity:0;stroke-dashoffset:0}}
svg:target *{animation:none!important}svg:target .request{display:none}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.request{display:none}}
@media print{*{animation:none!important}.request{display:none}}
'''
        title=(NAMES if self.lang=='cn' else EN)[self.study][0]
        result=f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" id="{self.id}-static" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" font-family="{FONT}" role="img" aria-labelledby="{self.id}-title {self.id}-desc">
<title id="{self.id}-title">{escape(title)}</title><desc id="{self.id}-desc">{escape(description)}</desc>
<defs>{''.join(self.defs)}<style>{css}</style></defs>{''.join(self.parts)}</svg>'''
        ET.fromstring(result)
        return result+'\n'


def identity(s):
    c=s.copy
    s.name_orbits(128 if s.mobile else 144,106)
    s.text(40 if s.mobile else 48,126,c['name'],56 if s.mobile else 64,700)
    s.text(24 if s.mobile else 48,180 if s.mobile else 178,c['tagline'],18 if s.mobile else 20,500,width=312 if s.mobile else 440)
    if not s.mobile:s.legend(48,208)
    # Contiguous tiers widen toward the foundation; these are supporting layers, not three peer cards.
    geometry=[(56,250,248,72),(40,322,280,76),(24,398,312,80)] if s.mobile else [(548,40,280,68),(532,108,312,72),(516,180,344,80)]
    terms=('应用层','模型服务层','基础设施层') if s.lang=='cn' else ('Application','Model serving','Infrastructure')
    tiers=dict(zip(('agent','inference','cloud'),geometry))
    for role,target,phase,inset in [('cloud','inference',2,20),('inference','agent',6,8)]:
        x,y,_,_=tiers[role];tx,ty,_,_=tiers[target]
        sy=y+(40 if role=='cloud' else 24);ey=ty+(44 if target=='inference' else 36)
        channel=tiers['cloud'][0]-inset
        route=f'M{x} {sy}H{channel+8}Q{channel} {sy} {channel} {sy-8}V{ey+8}Q{channel} {ey} {channel+8} {ey}H{tx}'
        marker=f'{s.id}-{role}-supports'
        s.defs.append(f'<marker id="{marker}" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto" markerUnits="userSpaceOnUse"><path d="M1 1L7 4 1 7" fill="none" stroke="{s.color(role)}" stroke-width="1.3"/></marker>')
        s.path(route,role,1.2,extra=f'opacity=".45" marker-end="url(#{marker})"')
        s.path(route,role,2.6,extra=f'class="request" pathLength="100" style="animation-delay:{phase}s" aria-hidden="true"')
    for i,role in reversed(list(enumerate(('agent','inference','cloud')))):
        x,y,w,h=tiers[role]
        s.add(f'<g id="{s.id}-{role}-layer" class="capability-layer">')
        s.rect(x,y,w,h,'paper',radius=8)
        wave_role='cache' if role=='inference' else role
        s.rect(x,y,w,h,role,role,8,extra=f'fill-opacity=".065" stroke-opacity=".35" data-wave-role="{wave_role}" data-wave-depth="8" data-wave-amplitude="3"')
        s.rect(x,y+12,3,h-24,role,extra=f'class="layer-signal" style="--delay:{(2-i)*4}s"')
        s.circle(x+20,y+24,4,role)
        s.text(x+34,y+29,c[role],16,600)
        s.text(x+w-14,y+28,terms[i],10 if not s.mobile else 11,color='muted',anchor='end')
        s.text(x+34,y+51,c[role+'_detail'],12 if not s.mobile else 13,color='muted',width=w-48,leading=18)
        s.add('</g>')
    s.proofs(24 if s.mobile else 48,522 if s.mobile else 250)
    s.text(180 if s.mobile else 688,506 if s.mobile else 294,c['caption'],12,color='muted',anchor='middle')


def gravity(s):
    c=s.copy;x=24 if s.mobile else 44
    s.text(x,90 if s.mobile else 104,c['name'],60 if s.mobile else 64,700)
    s.text(x,142 if s.mobile else 158,c['tagline'],20,500,width=312 if s.mobile else 440)
    s.legend(x,206 if s.mobile else 198)
    center=(180,370) if s.mobile else (684,144)
    specs=[dict(rx=152,ry=76,angle=-18,role='cloud',period=12,start=212,moon=6),dict(rx=128,ry=96,angle=36,role='agent',period=6,start=26,moon=5),dict(rx=104,ry=66,angle=-48,role='inference',period=4,start=148,moon=4.5)]
    s.planet_system(*center,62,specs,'cloud')
    s.text(center[0],center[1]+7,'AI',22,600,'#FFFFFF','middle')
    s.text(center[0],520 if s.mobile else 286,c['caption'],13,color='muted',anchor='middle')
    s.proofs(x,554 if s.mobile else 250)


def worlds(s):
    c=s.copy
    if s.mobile:
        s.text(24,76,c['name'],56,700)
        s.text(24,124,c['tagline'],20,500,width=312)
        s.proofs(24,174)
    else:
        s.text(40,88,c['name'],58,700)
        s.text(224,68,c['tagline'],20,500,width=612)
        s.proofs(224,94,False)
    for i,role in enumerate(('cloud','inference','agent')):
        x,y=(80,306+i*160) if s.mobile else (156+i*284,224)
        orbit=dict(rx=68 if s.mobile else 86,ry=34 if s.mobile else 40,angle=(-18,16,-26)[i],role=role,period=(12,6,4)[i],start=(240,45,145)[i],moon=4.5)
        s.planet_system(x,y,34 if s.mobile else 40,[orbit],role,role)
        if s.mobile:
            n=s.text(156,y-4,c[role],18,600,width=180)
            s.text(156,y+n+6,c[role+'_detail'],14,color='muted',width=180,leading=22)
        else:
            s.text(x,304,c[role],18,600,anchor='middle')
            s.text(x,330,c[role+'_detail'],12,color='muted',anchor='middle',width=256)
    if not s.mobile:
        s.path('M238 224H352 M522 224H636','rule',1,extra='stroke-dasharray="3 6"')


def work(s):
    c=s.copy
    s.name_orbits(132,108)
    s.text(44,126,c['name'],56 if s.mobile else 64,700)
    s.text(24 if s.mobile else 44,178,c['tagline'],18 if s.mobile else 20,500,width=312 if s.mobile else 438)
    s.legend(24 if s.mobile else 44,230 if s.mobile else 210)
    if s.mobile:
        s.path('M122 348Q254 334 254 478T98 606','rule',1,extra='stroke-dasharray="3 6"')
        objects=[(122,348,34,'cloud',12,210),(254,478,26,'inference',6,70),(98,606,28,'cloud',4,140)]
    else:
        s.path('M606 100Q674 124 722 220Q632 286 526 232Z','rule',1,extra='stroke-dasharray="3 6"')
        objects=[(606,100,34,'cloud',12,210),(722,220,26,'inference',6,70),(526,232,28,'cloud',4,140)]
    for x,y,r,role,period,start in objects:
        spec=dict(rx=r+22,ry=r*.65,angle=-20,role=role,period=period,start=start,moon=3.5)
        s.planet_system(x,y,r,[spec],role)
    if s.mobile:
        s.text(180,344,'Bison',18,600)
        s.text(180,370,c['builder'],13,color='muted',width=154)
        s.text(250,536,'Inference Cookbook',15,600,anchor='middle',width=184)
        s.text(156,598,'Cloud Native Cookbook',15,600,width=176)
        s.badge(24,714,312,c['author'],True,14)
    else:
        s.text(666,92,'Bison',18,600)
        s.text(666,116,c['builder'],13,color='muted')
        s.text(730,274,'Inference Cookbook',14,600,anchor='middle',width=184)
        s.text(526,286,'Cloud Native Cookbook',14,600,anchor='middle',width=190)
        s.badge(44,254,276,c['author'],True,13)


def system(s):
    c=s.copy
    if s.mobile:
        paths=[('M180 98V172','agent',0),('M156 244Q84 288 84 366','agent',2),('M204 244Q276 288 276 366','agent',2),('M84 418Q84 506 150 548','inference',4),('M276 418Q276 506 210 548','inference',4),('M180 676V708','cloud',6)]
        for d,color,phase in paths:s.beam(d,color,phase)
        s.path('M164 724H28Q20 724 20 716V220Q20 212 28 212H140','muted',1,extra=f'stroke-dasharray="4 5" marker-end="url(#{s.id}-arrow)"')
        s.path('M164 724H28Q20 724 20 716V220Q20 212 28 212H140','agent',2.8,extra='class="request" pathLength="100" style="animation-delay:8s" aria-hidden="true"')
        s.text(32,698,c['feedback'],12,color='muted')
        s.text(200,696,c['traces'],12,color='muted')
        s.path('M216 576H332Q340 576 340 584V860H336','rule',1,extra=f'marker-end="url(#{s.id}-arrow)"')
        nodes=[(180,72,24,'cloud','user'),(180,212,40,'agent','agent'),(84,392,26,'agent','tools'),(276,392,26,'agent','memory'),(180,576,36,'inference','inference'),(180,724,16,'cloud','eval')]
        for x,y,r,role,glyph in nodes:
            if glyph=='agent':s.planet_system(x,y,r,[dict(rx=78,ry=48,angle=-12,role='agent',period=12,start=20,moon=4)],role,glyph)
            else:s.sphere(x,y,r,role,glyph)
        s.text(180,30,c['user'],16,600,anchor='middle')
        s.text(180,286,c['orchestrator'],18,600,anchor='middle')
        s.text(180,310,c['agent_detail'],14,color='muted',anchor='middle')
        s.text(180,334,' · '.join(c[k] for k in ('planner','critic','guardrails')),12,color='muted',anchor='middle',width=310)
        for x,role in ((84,'tools'),(276,'memory')):
            s.text(x,444,c[role],15,600,anchor='middle')
            s.text(x,466,c[role+'_detail'],12,color='muted',anchor='middle',width=142,leading=18)
        s.text(180,634,c['inference_node'],18,600,anchor='middle')
        s.text(180,658,c['inference_detail'],14,color='muted',anchor='middle',width=308)
        s.text(180,766,c['eval'],16,600,anchor='middle')
        s.rect(24,812,312,112,'paper','rule',12)
        s.text(42,844,c['cloud_node'],18,600)
        s.text(42,872,c['k8s'],14,color='muted')
        s.text(42,898,f"{c['gpu']} · {c['tenants']}",14,color='muted',width=276)
    else:
        for d,color,phase in [('M82 196H264','agent',0),('M356 164Q438 116 518 116','agent',2),('M356 228Q438 264 518 264','agent',2),('M574 116Q686 116 754 168','inference',4),('M574 264Q684 264 752 224','inference',4)]:s.beam(d,color,phase)
        s.path('M780 158V34Q780 26 772 26H424','muted',1,extra=f'stroke-dasharray="4 5" marker-end="url(#{s.id}-arrow)"')
        s.path('M780 158V34Q780 26 772 26H424','cloud',2.8,extra='class="request" pathLength="100" style="animation-delay:6s" aria-hidden="true"')
        s.text(664,48,c['traces'],12,color='muted')
        s.path('M252 40H208Q200 40 200 48V156Q200 164 208 164H275','muted',1,extra=f'stroke-dasharray="4 5" marker-end="url(#{s.id}-arrow)"')
        s.path('M252 40H208Q200 40 200 48V156Q200 164 208 164H275','agent',2.8,extra='class="request" pathLength="100" style="animation-delay:8s" aria-hidden="true"')
        s.text(144,88,c['feedback'],12,color='muted')
        s.text(252,32,c['eval'],14,600)
        s.path('M780 316V352','rule',1,extra=f'marker-end="url(#{s.id}-arrow)"')
        s.sphere(56,196,24,'cloud','user')
        s.planet_system(316,196,52,[dict(rx=88,ry=66,angle=-12,role='agent',period=12,start=20,moon=4.5)],'agent','agent')
        s.sphere(546,116,28,'agent','tools');s.sphere(546,264,28,'agent','memory');s.sphere(780,196,38,'inference','inference')
        s.text(56,244,c['user'],14,600,anchor='middle',width=100)
        s.text(316,110,c['orchestrator'],18,600,anchor='middle')
        s.text(316,278,c['agent_detail'],12,color='muted',anchor='middle')
        s.text(316,302,' · '.join(c[k] for k in ('planner','critic','guardrails')),12,color='muted',anchor='middle',width=268)
        s.text(546,60,c['tools'],16,600,anchor='middle');s.text(546,82,c['tools_detail'],12,color='muted',anchor='middle')
        s.text(546,314,c['memory'],16,600,anchor='middle');s.text(546,336,c['memory_detail'],12,color='muted',anchor='middle')
        s.text(780,262,c['inference_node'],16,600,anchor='middle');s.text(780,282,c['inference_detail'],12,color='muted',anchor='middle',width=164,leading=18)
        s.rect(24,356,832,48,'paper','rule',12)
        s.glyph(48,380,'cloud',10,s.c['cloud']);s.text(68,386,c['cloud_node'],16,600)
        s.text(270,386,' · '.join(c[k] for k in ('k8s','gpu','tenants')),14,color='muted')


DRAW={'01-identity':identity,'02-gravity':gravity,'03-worlds':worlds,'04-work':work,'05-system':system}
HEIGHTS={'01-identity':(320,620),'02-gravity':(320,654),'03-worlds':(360,712),'04-work':(320,772),'05-system':(416,948)}


def adaptive_mobile(study,lang):
    """GitHub rewrites themed source media, so a width-only source owns mobile layout selection.

    Its SVG inherits the image parent's color scheme; both skins are derived from the existing
    theme outputs, keeping the palette and geometry in one generator.
    """
    assets=OUT/study/'assets'
    light=ET.parse(assets/f'{lang}-light-mobile.svg').getroot()
    dark=ET.parse(assets/f'{lang}-dark-mobile.svg').getroot()
    attrs=dict(light.attrib)
    attrs['id']=f'orbit-{study}-{lang}-mobile-static'
    root=ET.Element(NS+'svg',attrs)
    root.extend(deepcopy(light.find(NS+tag)) for tag in ('title','desc'))
    defs=ET.SubElement(root,NS+'defs')
    for theme,source in (('light',light),('dark',dark)):
        for element in source.find(NS+'defs'):
            if theme=='dark' and element.tag==NS+'style':
                continue
            defs.append(deepcopy(element))
        body=deepcopy(source.find(NS+'g'))
        body.set('class',f'theme-{theme}')
        root.append(body)
    switch=ET.SubElement(defs,NS+'style')
    switch.text='.theme-dark{display:none}@media(prefers-color-scheme:dark){.theme-light{display:none}.theme-dark{display:inline}}'
    (assets/f'{lang}-mobile.svg').write_text('<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='unicode')+'\n')


def readme(study,lang):
    filename='README_CN.md' if lang=='cn' else 'README.md'
    source=(ROOT/filename).read_text()
    # All unmodified figures still come from the original README assets.
    source=source.replace('./assets/','../../../assets/')
    blocks=list(re.finditer(r'<picture>.*?</picture>',source,re.S))
    index=1 if study=='05-system' else 0
    original=blocks[index]
    alt=re.search(r'alt="([^"]*)"',original.group()).group(1)
    block=f'''<picture>
  <source media="(max-width: 767px)" srcset="./assets/{lang}-mobile.svg">
  <source media="(prefers-color-scheme: dark)" srcset="./assets/{lang}-dark-desktop.svg">
  <source media="(prefers-color-scheme: light)" srcset="./assets/{lang}-light-desktop.svg">
  <img src="./assets/{lang}-light-desktop.svg" width="880" alt="{alt}">
</picture>'''
    result=source[:original.start()]+block+source[original.end():]
    (OUT/study/filename).write_text(result)


def build():
    for study,draw in DRAW.items():
        dest=OUT/study/'assets';dest.mkdir(parents=True,exist_ok=True)
        for lang in ('en','cn'):
            for theme in ('light','dark'):
                for mobile in (False,True):
                    s=SVG(study,lang,theme,mobile,HEIGHTS[study][mobile])
                    draw(s)
                    description=(NAMES if lang=='cn' else EN)[study][1]
                    result=s.finish(description)
                    if study=='01-identity':
                        root=ET.fromstring(result)
                        apply_response_motion(root,'hero',theme)
                        add_wave_surfaces(root,theme)
                        result='<?xml version="1.0" encoding="UTF-8"?>\n'+ET.tostring(root,encoding='unicode')+'\n'
                    (dest/f'{lang}-{theme}-{"mobile" if mobile else "desktop"}.svg').write_text(result)
            adaptive_mobile(study,lang)
            if study=='01-identity':
                for variant in ('light-desktop','dark-desktop','mobile'):
                    (ROOT/'assets'/f'hero-orbit-{lang}-{variant}.svg').write_bytes((dest/f'{lang}-{variant}.svg').read_bytes())
            readme(study,lang)
    combined=OUT/'combined';combined.mkdir(exist_ok=True)
    for name in ('README.md','README_CN.md'):
        source=(OUT/'01-identity'/name).read_text().replace('="./assets/','="../01-identity/assets/')
        target=list(re.finditer(r'<picture>.*?</picture>',source,re.S))[1]
        architecture=re.findall(r'<picture>.*?</picture>',(OUT/'05-system'/name).read_text(),re.S)[1]
        architecture=architecture.replace('="./assets/','="../05-system/assets/')
        (combined/name).write_text(source[:target.start()]+architecture+source[target.end():])
    gallery=['# 行星与轨道：五版 SVG 内容实验','当前选定 01「轨道标识」，三层能力已改为自下而上的承载关系。其余版本保留供回看。','下面的 GIF 用于看动效；SVG 是实际 README 资产，支持中英文、浅色／深色和独立手机布局。','**选定首屏：[轨道标识 README](01-identity/README.md) · [中文版](01-identity/README_CN.md)**','可选组合示例：[轨道标识＋架构星图](combined/README.md) · [中文版](combined/README_CN.md)；05 架构星图尚未应用到根目录首页。']
    for study,(name,summary) in NAMES.items():
        preview=f'{study}-layered.gif' if study=='01-identity' else f'{study}.gif'
        gallery += [f'## {study[:2]} · {name}',summary,f'![{name}动画](previews/{preview})',f'[English README]({study}/README.md) · [中文 README]({study}/README_CN.md) · [浅色 SVG]({study}/assets/en-light-desktop.svg) · [深色 SVG]({study}/assets/en-dark-desktop.svg)']
    gallery += ['## 再生成','在仓库根目录执行 `python3 scripts/render-orbit-studies.py` 生成 SVG 和 README，并更新已选定的根目录首屏资产。GIF 单独录制，修改 SVG 后需要重新录制预览。正文图见 [三层架构与核心机制](../cache-refresh/README.md)。']
    (OUT/'README.md').write_text('\n\n'.join(gallery)+'\n')
    print(f'Generated 50 SVGs, 12 README candidates and the gallery in {OUT}')


if __name__=='__main__':build()
