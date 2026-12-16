#!/usr/bin/env python3
"""Deterministic, dependency-free SVG assets for the V21 profile.
No scripts, external references, fonts, filters or remote assets in generated SVGs.
"""
from __future__ import annotations
import argparse
import json
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BG, PANEL, EDGE = '#10161A', '#192229', '#38484E'
FG, MUTED, ACCENT = '#F3F5EE', '#ABBBC0', '#C6F174'
MONO = 'ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace'
SANS = 'system-ui, -apple-system, Segoe UI, sans-serif'

def esc(value): return escape(str(value), quote=True)

def svg(w, h, title, desc, elements, style=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title desc">
  <title id="title">{esc(title)}</title><desc id="desc">{esc(desc)}</desc>
{style}
  <rect x="1" y="1" width="{w-2}" height="{h-2}" rx="12" fill="{BG}" stroke="{EDGE}" stroke-width="2"/>
  {elements}
</svg>\n'''

def txt(x,y,s,size=18,fill=FG,weight=400,font=MONO,extra=''):
    return f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" fill="{fill}" {extra}>{esc(s)}</text>'

def rect(x,y,w,h,fill=PANEL,stroke='none',rx=5,extra=''):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" {extra}/>'

def line(x1,y1,x2,y2,color=EDGE,width=1,extra=''):
    return f'<path d="M{x1} {y1} L{x2} {y2}" stroke="{color}" stroke-width="{width}" fill="none" {extra}/>'

def dot(x,y,r=4,color=ACCENT,extra=''):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{color}" {extra}/>'

PIXEL = {
    'V': ['10001','10001','10001','10001','01010','01010','00100'],
    '2': ['01110','10001','00001','00110','01000','10000','11111'],
    '1': ['00100','01100','00100','00100','00100','00100','01110'],
}

def pixel_mark(x,y,step):
    result=[]
    for k,ch in enumerate('V21'):
        for row,ls in enumerate(PIXEL[ch]):
            for col,v in enumerate(ls):
                cx=x+(k*6+col)*step; cy=y+row*step
                if v=='1':
                    result.append(rect(cx,cy,step-2,step-2,ACCENT,rx=max(1,step//8)))
                    result.append(rect(cx+2,cy+2,step-6,2,'#E4F8B1',rx=1))
                else:
                    result.append(rect(cx,cy,step-2,step-2,'#23302E',rx=max(1,step//8)))
    return ''.join(result)

def corners(x,y,w,h):
    return ''.join(f'<path d="M{a+dx*12} {b} L{a} {b} L{a} {b+dy*12}" fill="none" stroke="{ACCENT}" stroke-width="2" opacity=".65"/>' for a,b,dx,dy in [(x,y,1,1),(x+w,y,-1,1),(x,y+h,1,-1),(x+w,y+h,-1,-1)])

def grid(x,y,w,h,step=20):
    return ''.join([line(i,y,i,y+h,'#29373B',1) for i in range(x,x+w+1,step)]+[line(x,i,x+w,i,'#29373B',1) for i in range(y,y+h+1,step)])

def hero(mobile,p):
    if mobile:
        w,h=520,424; elements = [
            txt(24,34,'V21 / DEVELOPER INTERFACE',16,ACCENT,700), dot(488,29,5),
            line(24,49,496,49),
            rect(24,66,472,150,'#111A1C',EDGE,8), grid(34,76,452,130,20), corners(36,78,448,126),
            pixel_mark(120,85,16),
            txt(24,255,p['name_lines'][0],34,FG,750,SANS),txt(24,292,p['name_lines'][1],34,FG,750,SANS),
            txt(24,326,p['role'],22,ACCENT,600,SANS),txt(24,352,p['direction'],19,MUTED,500,SANS),
            line(24,369,496,369),txt(24,395,'SÃO PAULO · BRASIL',17,MUTED,600),
            txt(496,395,'V21',17,ACCENT,700,MONO,'text-anchor="end"')
        ]
    else:
        w,h=900,330; elements=[
            txt(30,36,'V21 / DEVELOPER INTERFACE',16,ACCENT,700),dot(668,30,5),txt(680,35,'SÃO PAULO · BRASIL',15,MUTED,600),
            line(30,53,870,53),
            txt(30,106,p['name_lines'][0],42,FG,750,SANS),txt(30,151,p['name_lines'][1],42,FG,750,SANS),
            txt(32,192,p['role'],25,ACCENT,650,SANS),txt(32,222,p['direction'],20,MUTED,500,SANS),
            line(32,243,440,243),txt(32,270,'WEB · SOFTWARE · AUTOMAÇÃO',16,MUTED,500),
            rect(495,70,375,220,'#111A1C',EDGE,8),grid(507,82,352,196,22),corners(508,82,349,195),
            pixel_mark(529,101,18),
            txt(532,260,'[ DIGITAL IDENTITY ]',14,MUTED,600),
            line(30,302,870,302),
            rect(30,313,19,3,ACCENT,rx=1),rect(53,313,8,3,ACCENT,rx=1),rect(65,313,3,3,ACCENT,rx=1),
            txt(870,318,'@Vitor-HenriqueAS',12,MUTED,500,MONO,'text-anchor="end"')
        ]
    # One restrained, nonessential sweep. If CSS is stripped, only the initial static line remains.
    scan_x, scan_y, scan_w = (36,207,448) if mobile else (508,277,349)
    elements.append(f'<rect class="sweep" x="{scan_x}" y="{scan_y}" width="{scan_w}" height="1" opacity="0.17" fill="{ACCENT}"/>')
    style='''<style>@keyframes scan {0%{opacity:.08} 45%{opacity:.26} 100%{opacity:.17}} .sweep{animation:scan 2.8s ease-in-out 1} @media(prefers-reduced-motion:reduce){.sweep{animation:none}}</style>'''
    return svg(w,h,p['name']+' — V21',p['role']+'; '+p['direction']+'; '+p['location']+'. Monograma pixelado V21, sem representação de rosto.',''.join(elements),style)

def icon(kind,x,y,color=ACCENT,scale=1):
    paths={
        'code':'<path d="M10 10L2 18l8 8M26 10l8 8-8 8M21 5L15 31"/>',
        'server':'<rect x="4" y="5" width="28" height="11" rx="2"/><rect x="4" y="20" width="28" height="11" rx="2"/><path d="M9 10h3M9 25h3M22 10h5M22 25h5"/>',
        'git':'<path d="M10 6v24M10 17h9a7 7 0 0 0 7-7v-1"/><circle cx="10" cy="6" r="3"/><circle cx="10" cy="30" r="3"/><circle cx="26" cy="7" r="3"/>',
        'spark':'<path d="M18 3l3.8 11.2L33 18l-11.2 3.8L18 33l-3.8-11.2L3 18l11.2-3.8Z"/><path d="M30 3v8M26 7h8"/>',
        'layers':'<path d="M18 4L3 12l15 8 15-8-15-8ZM3 18l15 8 15-8M3 24l15 8 15-8"/>',
        'target':'<circle cx="18" cy="18" r="13"/><circle cx="18" cy="18" r="6"/><path d="M18 0v8M18 28v8M0 18h8M28 18h8"/>',
        'catalog':'<rect x="4" y="4" width="28" height="28" rx="3"/><path d="M4 12h28M12 12v20M17 18h10M17 23h10M17 28h6"/>',
        'graph':'<path d="M5 4v27h27M9 24l7-7 6 3 8-12M9 31v-4M17 31v-7M24 31v-5M31 31V14"/><circle cx="30" cy="8" r="2.5"/>'
    }
    return f'<g transform="translate({x} {y}) scale({scale})" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{paths[kind]}</g>'

def module(x,y,w,h,m,num,mobile):
    out=[rect(x,y,w,h,PANEL,EDGE,8),rect(x+12,y+12,54,54,'#23312E','none',6),icon(m['icon'],x+21,y+21),
         txt(x+82,y+31,m['name'],21 if mobile else 19,FG,650,SANS)]
    for i,lab in enumerate(m['labels']):
        out.append(txt(x+82,y+55+i*22,lab,16 if mobile else 14,MUTED,500,MONO))
    return ''.join(out)

def stack(mobile,p):
    mods=p['stack']; out=[]
    if mobile:
        w,h=520,562;out=[txt(24,32,'STACK / MÓDULOS',17,ACCENT,700),line(24,46,496,46)]
        for i,m in enumerate(mods):out.append(module(24,56+i*99,472,90,m,i,mobile))
    else:
        w,h=900,360;out=[txt(24,32,'STACK / MÓDULOS',17,ACCENT,700),rect(769,20,107,22,'#26352D',rx=4),txt(822,36,'V21',14,ACCENT,700,MONO,'text-anchor="middle"'),line(24,46,876,46)]
        for i,m in enumerate(mods):
            x=24+(i%2)*432;y=56+(i//2)*100;ww=420 if i<4 else 852
            out.append(module(x,y,ww,88,m,i,mobile))
    return svg(w,h,'Stack V21','Módulos de front-end, back-end, qualidade, inteligência artificial e aprendizado. Detalhamento em texto abaixo.',''.join(out))

def history(mobile=False):
    w,h=(520,280) if mobile else (900,248)
    x=37; y0=94; step=47 if mobile else 40
    entries=[('HEAD','Evolução Full Stack','Automações e IA'),('WORK','Projetos autorais','Produto digital'),('PRO','Livexa','Front-end e e-commerce'),('BASE','Sistemas de Informação','Formação acadêmica')]
    out=[txt(24,33,'$ git log --graph --oneline',17,ACCENT,700),txt(w-24,34,'METÁFORA',13,MUTED,600,MONO,'text-anchor="end"'),line(24,48,w-24,48),line(x,y0,x,y0+(len(entries)-1)*step,ACCENT,2)]
    for i,(stage,label,detail) in enumerate(entries):
        y=y0+i*step;out.extend([dot(x,y,5,ACCENT),dot(x,y,2,BG),txt(54,y+5,stage,14,ACCENT,700)])
        if mobile:
            out.extend([txt(117,y-1,label,19,FG,650,SANS),txt(117,y+19,detail,15,MUTED,500,SANS)])
        else:
            out.extend([txt(132,y+5,label,22,FG,650,SANS),txt(540,y+5,detail,18,MUTED,500,SANS)])
    return svg(w,h,'Histórico de desenvolvimento','Linha do tempo conceitual: Sistemas de Informação, Livexa, projetos autorais e evolução Full Stack; sem hashes ou commits simulados.',''.join(out))

def project(m):
    w,h=900,140;ac=m['accent'];out=[rect(18,18,104,104,'#182629',EDGE,9),grid(28,28,84,84,14),icon(m['icon'],51,49,ac,1.2),
       txt(144,47,m['type'],15,ac,700),txt(144,80,m['name'],30,FG,750,SANS),txt(144,106,m['subtitle'],18,MUTED,500,SANS),
       line(794,20,794,120),txt(841,78,'↗',35,ac,650,MONO,'text-anchor="middle"')]
    return svg(w,h,m['name'],m['type']+' — '+m['subtitle']+'.', ''.join(out))

def activity(d,mobile=False):
    w,h=(520,238) if mobile else (900,166)
    count=d['repo_count']; date=d['as_of']; langs=d.get('primary_languages')
    if langs is None: lang_text='Linguagens: consulte os repositórios'
    elif langs: lang_text='Linguagens por repo: '+ ' · '.join(f"{x['name']} {x['count']}" for x in langs[:3])
    else: lang_text='Linguagens: sem dados classificáveis'
    if len(lang_text)>43: lang_text=lang_text[:42]+'…'
    recent=d.get('recent_repositories'); recent_text='Atividade: veja a timeline nativa do GitHub'
    if recent:
        name=recent[0]['name'];name=name if len(name)<=17 else name[:16]+'…'
        recent_text=f"Push: {name} · {recent[0]['pushed_at'][:10]}"
    if mobile:
        out=[txt(24,34,'PUBLIC / REPOS',17,ACCENT,700),line(24,48,496,48),txt(24,118,str(count),57 if count<100 else 35,FG,750,SANS),txt(140,82,'Repositórios públicos',23,FG,650,SANS),txt(140,110,'Exclui este perfil',18,MUTED,500,SANS),line(24,135,496,135),txt(24,163,lang_text,16,FG,500),txt(24,191,recent_text[:43],15,MUTED,500),txt(24,218,'Snapshot: '+date,15,MUTED,500)]
    else:
        out=[txt(24,35,'PUBLIC / REPOS',17,ACCENT,700),line(24,48,876,48),txt(26,117,str(count),58 if count<100 else 35,FG,750,SANS),
         txt(130,83,'Repositórios públicos',23,FG,650,SANS),txt(130,108,'exclui este perfil',17,MUTED,500,SANS),
         txt(130,139,'Snapshot: '+date,14,MUTED,500),line(423,60,423,144),txt(447,88,lang_text,15,FG,500),txt(447,118,recent_text,14,MUTED,500)]
    return svg(w,h,'Atividade pública no GitHub',f'{count} repositórios públicos, excluindo o perfil. Snapshot de {date}. {lang_text}. {recent_text}.',''.join(out))

def footer():
    return svg(900,76,'Assinatura V21','V21 — Developer Interface: Portfólio e contato profissional.',rect(20,20,65,36,'#23312E',rx=5)+txt(52,44,'V21',23,ACCENT,750,MONO,'text-anchor="middle"')+txt(105,44,'DEVELOPER INTERFACE',17,FG,650)+line(395,38,845,38,EDGE,2)+dot(868,38,5))

def output_files():
    p=json.loads((ROOT/'data/profile.json').read_text(encoding='utf-8'))
    d=json.loads((ROOT/'data/activity.json').read_text(encoding='utf-8'))
    files={'assets/hero.svg':hero(False,p),'assets/hero-mobile.svg':hero(True,p),'assets/history.svg':history(False),'assets/history-mobile.svg':history(True),'assets/stack.svg':stack(False,p),'assets/stack-mobile.svg':stack(True,p),'assets/activity/public.svg':activity(d),'assets/activity/public-mobile.svg':activity(d,True),'assets/footer.svg':footer()}
    for project_data in p['projects']:files[f"assets/projects/{project_data['slug']}.svg"]=project(project_data)
    return files

def main():
    ap=argparse.ArgumentParser();ap.add_argument('--check',action='store_true');args=ap.parse_args()
    errors=[]
    for rel,content in output_files().items():
        target=ROOT/rel
        if args.check:
            if not target.exists() or target.read_text(encoding='utf-8')!=content:errors.append(rel)
        else:
            target.parent.mkdir(parents=True,exist_ok=True);target.write_text(content,encoding='utf-8',newline='\n')
    if errors:
        print('Assets desatualizados: '+', '.join(errors),file=sys.stderr);return 1
    print('Assets SVG verificados' if args.check else 'Assets SVG gerados');return 0

if __name__=='__main__':raise SystemExit(main())
