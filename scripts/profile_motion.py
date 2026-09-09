"""Shared module responses and wave surfaces for the profile SVGs.

Labels and connector geometry stay intact. Only decorative surfaces and glyphs
respond, and the complete static diagram remains available with reduced motion.
"""
import xml.etree.ElementTree as E

NS='{http://www.w3.org/2000/svg}'
COLORS={'light':{'agent':'#765AD6','cloud':'#387BD5','cache':'#209780'},'dark':{'agent':'#A68AF4','cloud':'#679FEF','cache':'#58C6AD'}}

def elem(tag,**attrs):
    return E.Element(NS+tag,{k.replace('_','-'):str(v) for k,v in attrs.items()})


def css_class(node,name):
    node.set('class',(node.get('class','')+' '+name).strip())


def add_style(root,text):
    E.SubElement(root.find(NS+'defs'),NS+'style').text=text


def bounds(rect):
    return tuple(float(rect.get(k)) for k in ('x','y','width','height'))


def append_after(root,target,node):
    for parent in root.iter():
        if target in list(parent):parent.insert(list(parent).index(target)+1,node);return
    raise ValueError('Missing parent')


def decorative(node):
    node.set('aria-hidden','true');node.set('focusable','false');return node


def response_plate(root,g,color,delay):
    rect=g.find(NS+'rect');x,y,w,h=bounds(rect)
    plate=decorative(elem('rect',x=x+2,y=y+2,width=w-4,height=h-4,rx=rect.get('rx',8),fill=color,opacity=0,**{'class':'fx-response'}))
    plate.set('style',f'animation-delay:{delay-6:g}s')
    # The original boundary and label remain stationary; a surface responds inside it.
    append_after(root,rect,plate)


def apply_response_motion(root, section, theme):
    colors=COLORS[theme]
    # Start in the repeating cycle; late stages should not wait through a cold first loop.
    add_style(root, '''.request,.flow,.parallel-flow{display:none!important}
.layer-signal{animation:none!important;opacity:.45}
''')
    if section=='hero':
        body=root.find(NS+'g')
        for node in list(body):
            if node.tag==NS+'path' and (node.get('marker-end') or node.get('class')=='request'):
                body.remove(node)
        for i,g in enumerate(root.findall('.//'+NS+'g[@class="capability-layer"]')):
            response_plate(root,g,colors[('cloud','cache','agent')[i]],i*2)
    else:
        # Find published semantic nodes by their labels, independent of generated IDs.
        groups={''.join(g.find(NS+'text').itertext()):g for g in root.findall('.//'+NS+'g[@class="node"]') if g.find(NS+'text') is not None}
        for names,role,delays in [
            (('评测','改进','验证') if '评测' in groups else ('Evaluate','Improve','Verify'),'agent',(2,3,4)),
            (('Router','Prefill','Decode'),'cloud',(0,1,2.5)),
            (('Scheduler','KV Connector','Worker','分层 KV 存储' if '分层 KV 存储' in groups else 'Tiered KV Store'),'cache',(0,1,2,4)),
        ]:
            for name,delay in zip(names,delays):response_plate(root,groups[name],colors[role],delay)
        for i,circle in enumerate(root.findall(NS+'circle')):
            css_class(circle,'fx-beat');circle.set('style',f'animation-delay:{i*.7-6:g}s')
        for pool_index,name in enumerate(('Prefill','Decode')):
            for j,rect in enumerate([r for r in groups[name].findall(NS+'rect') if r.get('width')=='22']):
                pool=groups[name];pos=list(pool).index(rect);inner=list(pool)[pos+1]
                tile=elem('g',**{'class':'fx-pod','style':f'animation-delay:{pool_index*1.5+j*.3-6:g}s'})
                pool.remove(rect);pool.remove(inner);tile.extend((rect,inner));pool.insert(pos,tile)
        worker=groups['Worker'];wx,wy,_,_=bounds(worker.find(NS+'rect'))
        store=groups.get('分层 KV 存储',groups.get('Tiered KV Store'));sx,sy,_,_=bounds(store.find(NS+'rect'))
        for parent,x,y,phase in [(worker,wx+12,wy+51,2),*((store,sx+162,sy+37+j*20,3.5+j*.5) for j in range(3))]:
            for tile in range(3):
                block=decorative(elem('rect',x=x+tile*10,y=y,width=7,height=6,rx=1,fill=colors['cache'],opacity='.22',**{'class':'fx-cache'}))
                block.set('style',f'animation-delay:{phase+tile*.1-6:g}s');parent.append(block)
    add_style(root,''' .fx-response{animation:respond 6s ease-in-out infinite}
@keyframes respond{0%,28%,100%{opacity:0}7%,18%{opacity:.17}}
.fx-beat,.fx-pod,.fx-cache{transform-box:fill-box;transform-origin:center;animation:beat 6s ease-in-out infinite}
@keyframes beat{0%,24%,100%{transform:scale(1)}7%,14%{transform:scale(1.65)}}
.fx-pod{animation-name:pod}
@keyframes pod{0%,28%,100%{transform:translateY(0) scale(1)}7%,18%{transform:translateY(-3px) scale(1.12)}}
.fx-cache{animation-name:cache}
@keyframes cache{0%,30%,100%{opacity:.22;transform:scaleX(.8)}8%,20%{opacity:.85;transform:scaleX(1)}}
''')
    add_style(root, '''svg:target *{animation:none!important}
svg:target .fx-beat,svg:target .fx-pod,svg:target .fx-cache{transform:none!important}
svg:target .fx-response,svg:target .fx-cache{display:none!important}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.fx-beat,.fx-pod,.fx-cache{transform:none!important}.fx-response,.fx-cache{display:none!important}}
@media print{*{animation:none!important}.fx-beat,.fx-pod,.fx-cache{transform:none!important}.fx-response,.fx-cache{display:none!important}}
''')


def add_wave_surfaces(root, theme):
    """Fill explicitly marked surfaces behind their labels with two seamless waves."""
    surfaces=[r for r in root.iter(NS+'rect') if r.get('data-wave-role')]
    if not surfaces:
        return
    defs=root.find(NS+'defs')
    for index,rect in enumerate(surfaces):
        x,y,w,h=bounds(rect)
        color=COLORS[theme][rect.get('data-wave-role')]
        depth=float(rect.get('data-wave-depth',12))
        baseline=y+float(rect.get('data-wave-crest',h-depth))
        amplitude=float(rect.get('data-wave-amplitude',min(5,depth/2)))
        clip_id=root.get('id')+f'-wave-{index}'
        clip=E.SubElement(defs,NS+'clipPath',{'id':clip_id})
        clip.append(elem('rect',x=x+1,y=y+1,width=w-2,height=h-2,rx=rect.get('rx',0)))
        wave=decorative(elem('g',clip_path=f'url(#{clip_id})',**{'class':'fx-wave-surface'}))
        for band in range(2):
            yy=baseline+band*3
            parts=[f'M{x-w} {yy}']
            for i in range(4):
                xx=x-w+i*w
                parts.append(f'C{xx+w*.25} {yy-amplitude} {xx+w*.25} {yy-amplitude} {xx+w*.5} {yy}C{xx+w*.75} {yy+amplitude} {xx+w*.75} {yy+amplitude} {xx+w} {yy}')
            parts.append(f'L{x+3*w} {y+h+10}H{x-w}Z')
            path=elem('path',d=' '.join(parts),fill=color,opacity=.11 if band==0 else .09,**{'class':'fx-wave'})
            path.set('style',f'--travel:{-w}px;animation-duration:{6 if band==0 else 3}s;animation-delay:{-index*.6-band*1.5}s')
            wave.append(path)
        append_after(root,rect,wave)
    add_style(root,'''.fx-wave{animation:wave-drift 6s linear infinite}
@keyframes wave-drift{to{transform:translateX(var(--travel))}}
svg:target *{animation:none!important}svg:target .fx-wave-surface{display:none!important}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.fx-wave-surface{display:none!important}}
@media print{*{animation:none!important}.fx-wave-surface{display:none!important}}
''')
