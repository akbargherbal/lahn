# -*- coding: utf-8 -*-
import re, sqlite3, math, json, sys

TXT='/tmp/opencode/dataset/track/kurd_antara_mullaq_21072026_007_982e3dca.txt'
DB='/content/kurd_antara_mullaq_21072026_007_982e3dca/db/music.db'
VOWELS='\u064e\u064f\u0650\u064b\u064c\u064d'
SECTION_WORDS=('intro','verse','chorus','pre-chorus','prechorus','bridge','outro','hook','break','solo','refrain')

def parse_lyrics(path):
    txt=open(path,encoding='utf-8').read()
    lines=txt.split('\n')
    # header = first line(s) before [Lyrics]
    header=[]; sections=[]; cur=None; cur_sec=None
    for ln in lines:
        s=ln.strip()
        if not s: continue
        m=re.fullmatch(r'\[(.+?)\]', s)
        if m:
            tag=m.group(1).strip()
            if tag.lower()=='lyrics': continue
            head=tag.split('|')[0].strip()
            if any(head.lower().startswith(w) for w in SECTION_WORDS):
                sec={'tag':tag,'label':head,'note':'|'.join(tag.split('|')[1:]).strip(),'lines':[]}
                sections.append(sec); cur=sec; cur_sec=sec
            else:
                # production note inside current section (e.g. [distorted guitar swell])
                if cur_sec is not None: cur_sec.setdefault('inline_notes',[]).append(tag)
                continue
            continue
        if cur is None:
            header.append(s); continue
        txt_line=s.rstrip('.…').strip()
        if not txt_line: continue
        words=txt_line.split()
        wl=[]
        for w in words:
            n=sum(1 for ch in w if ch in VOWELS) + w.count('\u0622')
            wl.append({'text':w,'syllables':n})
        cur['lines'].append({'text':txt_line,'words':wl,'n_syllables':sum(x['syllables'] for x in wl)})
    return {'header':header,'sections':sections}

L=parse_lyrics(TXT)
for s in L['sections']:
    print(s['label'], '| lines',len(s['lines']), '| syl', sum(l['n_syllables'] for l in s['lines']), '| inline', s.get('inline_notes'))
print('total lines', sum(len(s['lines']) for s in L['sections']), 'total syl', sum(l['n_syllables'] for s in L['sections'] for l in s['lines']))

con=sqlite3.connect(DB)
notes=[tuple(x) for x in con.execute("select onset_s,offset_s,pitch from notes where voice='vocal' order by onset_s, idx")]
N=len(notes); print('vocal notes',N)
# blocks
blocks=[]; cur=[0]
for i in range(1,N):
    if notes[i][0]-notes[i-1][1] > 5.0:
        blocks.append(cur); cur=[i]
    else:
        cur.append(i)
blocks.append(cur)
print('blocks:', [(len(b), round(notes[b[0]][0],2), round(notes[b[-1]][1],2)) for b in blocks])

def gap_at(notes, j):
    return notes[j][0]-notes[j-1][1] if j>0 else 99.0

# ---- 1) map lyric sections -> blocks via DP (keep order, at least 1 section per block)
secs=[(s['label'], sum(l['n_syllables'] for l in s['lines']), len(s['lines'])) for s in L['sections']]
B=len(blocks)
INF=1e18
# dp over sections
nS=len(secs)
from functools import lru_cache
@lru_cache(None)
def cost_group(i,j,b):
    syl=sum(secs[k][1] for k in range(i,j+1)); ratio=len(blocks[b])/syl
    return ratio
best=None
import itertools
# brute force compositions via recursion (nS small)
res=[]
def rec(i,b,acc):
    if b==B-1:
        if i<nS:
            res.append((acc+[(i,nS-1)], None)); return
        return
    for j in range(i,nS-(B-1-b)+1):
        rec(j+1,b+1,acc+[(i,j)])
rec(0,0,[])
def score(comp):
    ratios=[len(blocks[b])/sum(secs[k][1] for k in range(i,j+1)) for b,(i,j) in enumerate(comp)]
    mean=sum(ratios)/len(ratios)
    return sum((r-mean)**2 for r in ratios)
comp=min(res,key=lambda x:score(x[0]))[0]
print('\nsection→block mapping:')
for b,(i,j) in enumerate(comp):
    print('  block',b,'notes',len(blocks[b]),'<-',[secs[k][0] for k in range(i,j+1)], 'ratio', round(len(blocks[b])/sum(secs[k][1] for k in range(i,j+1)),3), 'cost', round(score(comp),4))

# ---------- 2) line boundaries inside a block ----------
def split_lines(n_onsets, n_offsets, line_sylls, r=None, w_r=0.6, w_gap=6.0, small_gap=0.05, pen_legato=2.0):
    Nn=len(n_onsets); Ln=len(line_sylls)
    if r is None: r=Nn/sum(line_sylls)
    gaps=[n_onsets[j]-n_offsets[j-1] for j in range(1,Nn)]
    def gapb(j):  # boundary at note j (j>=1)
        return n_onsets[j]-n_offsets[j-1]
    INF=1e18
    dp=[[INF]*(Nn+1) for _ in range(Ln+1)]; back=[[0]*(Nn+1) for _ in range(Ln+1)]
    dp[0][0]=0.0
    for l in range(1,Ln+1):
        s=line_sylls[l-1]; exp=r*s
        for i in range(l, Nn-(Ln-l)+1):
            best=INF; bj=0
            for j in range(l-1, i):
                if dp[l-1][j]>=INF: continue
                k=i-j
                c=w_r*(k-exp)**2
                if j>0:
                    g=gapb(j)
                    c-=w_gap*min(g,1.6)
                    if g<small_gap: c+=pen_legato
                if dp[l-1][j]+c<best: best=dp[l-1][j]+c; bj=j
            dp[l][i]=best; back[l][i]=bj
    # backtrack
    ends=[]; i=Nn
    for l in range(Ln,0,-1):
        j=back[l][i]; ends.append((j,i)); i=j
    ends.reverse()
    return ends, dp[Ln][Nn]

print('\n=== line boundaries ===')
all_lines=[]
for b,(i,j) in enumerate(comp):
    idxs=blocks[b]; ons=[notes[k][0] for k in idxs]; offs=[notes[k][1] for k in idxs]
    lsyl=[]; lmeta=[]
    for k in range(i,j+1):
        for li,l in enumerate(L['sections'][k]['lines']):
            lsyl.append(l['n_syllables']); lmeta.append((L['sections'][k]['label'],li,l))
    spans,cost=split_lines(ons,offs,lsyl)
    print(f"\nBLOCK {b} n={len(idxs)} ratio={len(idxs)/sum(lsyl):.3f} cost={cost:.1f}")
    for (a,z),(label,li,l) in zip(spans,lmeta):
        n=z-a
        gb=round(ons[a]-offs[a-1],2) if a>0 else None
        print(f"  {label:8s} L{li+1}  notes {a:3d}-{z-1:3d} ({n:2d}) syl={l['n_syllables']:2d} ratio={n/l['n_syllables']:.2f} gap_before={gb} | {l['text'][:45]}")
        all_lines.append({'block':b,'onset':ons[a],'offset':offs[z-1],'notes':(idxs[a],idxs[z-1]),'label':label,'text':l['text'],'n_syl':l['n_syllables'],'n_notes':n})
