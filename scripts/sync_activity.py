#!/usr/bin/env python3
"""Fetch only the public GitHub repositories endpoint and produce a safe snapshot.
No authentication, private repository access, third-party services or arbitrary URLs.
"""
from __future__ import annotations
import argparse
from collections import Counter
from datetime import datetime, timezone
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT=Path(__file__).resolve().parents[1]
ACCOUNT='Vitor-HenriqueAS'
OUTPUT=ROOT/'data/activity.json'
REPO_NAME=re.compile(r'^[A-Za-z0-9_.-]{1,100}$')

def valid_date(value):
    if not isinstance(value,str):return None
    try:
        return datetime.fromisoformat(value.replace('Z','+00:00')).astimezone(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    except (ValueError,OverflowError):return None

def snapshot(items,as_of):
    if not isinstance(items,list):raise ValueError('Resposta deve ser uma lista de repositórios')
    by_id={}
    for item in items:
        if not isinstance(item,dict):continue
        # Defense in depth: do not allow non-public, foreign or profile repositories into the output.
        owner=item.get('owner') or {}
        if not isinstance(owner,dict) or str(owner.get('login','')).casefold()!=ACCOUNT.casefold():continue
        if item.get('private') is not False or item.get('visibility','public')!='public':continue
        name=item.get('name')
        if not isinstance(name,str) or not REPO_NAME.fullmatch(name) or name.casefold()==ACCOUNT.casefold():continue
        by_id[name.casefold()]=item
    public=list(by_id.values())
    langs=Counter()
    recent=[]
    for item in public:
        language=item.get('language')
        if isinstance(language,str) and 1<=len(language)<=28 and re.fullmatch(r'[\w +#().-]+',language):langs[language]+=1
        pushed=valid_date(item.get('pushed_at'))
        if pushed:recent.append({'name':item['name'],'pushed_at':pushed})
    recent.sort(key=lambda x:(x['pushed_at'],x['name'].casefold()),reverse=True)
    ranked=sorted(langs.items(),key=lambda pair:(-pair[1],pair[0].casefold()))
    return {'schema':1,'account':ACCOUNT,'as_of':as_of,'source':'GitHub REST API — public repositories',
            'repo_count':len(public),'primary_languages':[{'name':a,'count':b} for a,b in ranked],
            'recent_repositories':recent[:3]}

def fetch_public():
    all_items=[]
    for page in range(1,21):
        url='https://api.github.com/users/'+ACCOUNT+'/repos?'+urlencode({'type':'owner','sort':'full_name','direction':'asc','per_page':100,'page':page})
        req=Request(url,headers={'Accept':'application/vnd.github+json','User-Agent':'V21-Profile-Public-Snapshot','X-GitHub-Api-Version':'2022-11-28'})
        with urlopen(req,timeout=20) as res:
            if not res.geturl().startswith('https://api.github.com/'):raise RuntimeError('Destino API inesperado')
            data=json.loads(res.read(5_000_001).decode('utf-8'))
        if not isinstance(data,list) or len(data)>100:raise RuntimeError('Resposta API não reconhecida')
        all_items.extend(data)
        if len(data)<100:return all_items
    raise RuntimeError('Limite de paginação atingido; snapshot anterior preservado')

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--fetch',action='store_true',required=True);parser.parse_args()
    try:
        result=snapshot(fetch_public(),datetime.now(timezone.utc).date().isoformat())
        # Empty results may be genuine, but an abrupt disappearance is suspicious. Keep existing data for human review.
        existing=json.loads(OUTPUT.read_text(encoding='utf-8')) if OUTPUT.exists() else None
        if result['repo_count']==0 and existing and existing.get('repo_count',0)>0:raise RuntimeError('A API retornou zero repositórios; revisar antes de substituir')
        tmp=OUTPUT.with_suffix('.tmp');tmp.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');tmp.replace(OUTPUT)
        print(f"Snapshot atualizado: {result['repo_count']} repositórios públicos. Revise o diff antes de publicar.")
        return 0
    except (OSError,ValueError,RuntimeError) as exc:
        print(f'Snapshot não atualizado: {exc.__class__.__name__}. Dados anteriores mantidos.',file=sys.stderr);return 1

if __name__=='__main__':raise SystemExit(main())
