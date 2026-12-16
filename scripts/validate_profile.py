#!/usr/bin/env python3
"""Validate assets, relative references, accessible labels and automation boundaries."""
from __future__ import annotations
import json, re, sys, subprocess
from pathlib import Path
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
SVG_NS='{http://www.w3.org/2000/svg}'

def contrast(a,b):
    def lum(hex):
        rgb=[int(hex[i:i+2],16)/255 for i in (1,3,5)]
        lin=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
        return sum(c*v for c,v in zip((.2126,.7152,.0722),lin))
    hi,lo=sorted([lum(a),lum(b)],reverse=True);return (hi+.05)/(lo+.05)

def main():
    readme=(ROOT/'README.md').read_text(encoding='utf-8'); errors=[]
    for img in re.findall(r'<img\b[^>]*>',readme,re.I):
        if not re.search(r'alt="[^"]+"',img):errors.append('Imagem HTML sem alt')
    for alt,url in re.findall(r'!\[([^\]]*)\]\(([^)]+)\)',readme):
        if not alt.strip():errors.append(f'Markdown sem alt {url}')
    paths=re.findall(r'(?:src|srcset)="([^"]+)"',readme)+re.findall(r'\]\(([^)]+)\)',readme)
    for path in paths:
        if path.startswith(('https://','#')):continue
        if path.startswith(('http:','javascript:','data:','file:','/')) or '..' in Path(path).parts:errors.append(f'Referência não permitida {path}')
        elif not (ROOT/path).is_file():errors.append(f'Referência local ausente {path}')
    svgs=list((ROOT/'assets').rglob('*.svg')); total=0
    for f in svgs:
        contents=f.read_text(encoding='utf-8');total+=f.stat().st_size
        try:
            root=ET.fromstring(contents)
            if root.tag!=SVG_NS+'svg' or not root.attrib.get('viewBox'):errors.append(f'Raiz/viewport inválidos {f.name}')
            if root.find(SVG_NS+'title') is None or root.find(SVG_NS+'desc') is None:errors.append(f'Sem título/descrição {f.name}')
            for node in root.iter():
                tag=node.tag.rsplit('}',1)[-1]
                if tag in ('script','foreignObject','iframe','image','a'):errors.append(f'Elemento proibido {tag}: {f.name}')
                for key,val in node.attrib.items():
                    if key.lower().startswith('on') or 'href' in key or 'url(' in val or 'javascript:' in val:errors.append(f'Atributo proibido {key}: {f.name}')
        except ET.ParseError:errors.append(f'XML inválido {f.name}')
        if '<!DOCTYPE' in contents or '<!ENTITY' in contents or '@import' in contents or f.stat().st_size>50000:errors.append(f'Asset inseguro/grande demais {f.name}')
    if total>100000:errors.append(f'Tamanho total SVG > 100KB: {total}')
    d=json.loads((ROOT/'data/activity.json').read_text(encoding='utf-8'))
    if d['repo_count']<0 or d['account']!='Vitor-HenriqueAS':errors.append('Snapshot inválido')
    for f in (ROOT/'.github/workflows').glob('*.yml'):
        s=f.read_text(encoding='utf-8')
        if 'contents: read' not in s or re.search(r'contents:\s*write|pull-requests:\s*write|git\s+push|pull_request_target|\bsecrets\.', s):errors.append(f'Permissões excessivas ou publicação automática: {f.name}')
        for use in re.findall(r'uses:\s*([^\n]+)',s):
            if not re.fullmatch(r'actions/(checkout|upload-artifact)@[0-9a-f]{40}',use.strip()):errors.append(f'Action não fixada {use}')
    pairs=[('#F3F5EE','#10161A'),('#ABBBC0','#10161A'),('#ABBBC0','#192229'),('#C6F174','#10161A'),('#F3BB78','#10161A'),('#8ED1DC','#10161A')]
    for fg,bg in pairs:
        if contrast(fg,bg)<4.5:errors.append(f'Contraste < 4.5:1: {fg} {bg}')
    if subprocess.run([sys.executable,str(ROOT/'scripts/generate_assets.py'),'--check']).returncode:errors.append('Assets não reprodutíveis')
    if errors:
        print('\n'.join(errors),file=sys.stderr);return 1
    print(f'OK — {len(svgs)} SVGs XML válidos, {total:,} bytes; referências locais, alt, contraste e workflows verificados.')
    print('Contraste mínimo de texto verificado: '+f'{min(contrast(a,b) for a,b in pairs):.2f}:1')
    return 0

if __name__=='__main__':raise SystemExit(main())
