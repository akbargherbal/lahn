# -*- coding: utf-8 -*-
import sqlite3
VOWELS=set('\u064e\u064f\u0650\u064b\u064c\u064d')
MARKS=set('\u064e\u064f\u0650\u064b\u064c\u064d\u0651\u0652\u0670')
MADDA='\u0622'

def syllabify(word):
    # units = base letter + following marks
    units=[]; i=0
    while i<len(word):
        ch=word[i]; j=i+1
        while j<len(word) and word[j] in MARKS: j+=1
        units.append(word[i:j]); i=j
    syls=[]; cur=''
    for u in units:
        has_vowel=any(c in VOWELS for c in u) or u.startswith(MADDA)
        if has_vowel:
            if cur: syls.append(cur); cur=''
            cur=u
        else:
            cur+=u
    if cur: syls.append(cur)
    return syls

def align_line(ons, offs, words, r=None, w_s=1.0, w_f=0.3, gap_big=0.5, gap_mid=0.2, bonus=3.0, bonus_mid=1.0, pen=6.0, pen_mid=2.0):
    """words: list of {'text','syllables'} where syllables is list[str]"""
    syls=[]  # (word_idx, syl_in_word, text, is_word_start)
    for wi,w in enumerate(words):
        for si,s in enumerate(w['syllables']):
            syls.append((wi,si,s,si==0))
    S=len(syls); N=len(ons)
    if r is None: r=N/S
    def g(j): return ons[j]-offs[j-1]
    INF=1e18
    dp=[[INF]*(N+1) for _ in range(S+1)]; back=[[0]*(N+1) for _ in range(S+1)]
    dp[0][0]=0.0
    for a in range(1,S+1):
        wi,si,_,is_ws=syls[a-1]
        for i in range(a, N-(S-a)+1):
            best=INF; bj=0
            for j in range(a-1, i):
                if dp[a-1][j]>=INF: continue
                k=i-j
                c=(w_s if a<S else w_f)*(k-r)**2
                if j>0:
                    gp=g(j)
                    if gp>gap_big:
                        c += -bonus if is_ws else pen
                    elif gp>gap_mid:
                        c += -bonus_mid if is_ws else pen_mid
                v=dp[a-1][j]+c
                if v<best: best=v; bj=j
            dp[a][i]=best; back[a][i]=bj
    # backtrack
    spans=[]; i=N
    for a in range(S,0,-1):
        j=back[a][i]; spans.append((j,i)); i=j
    spans.reverse()
    return spans

if __name__=='__main__':
    for w in ['وَمُحَلِّمٌ','يَسْعَوْنَ','لِوَائِهِمْ','آلِ','آسَيْتُهُ','الْمُحَاوَرَةُ','اشْتَكَى','مُذَمَّمِ','الْأَدْلَمِ']:
        print(w, syllabify(w))

# ---- build full alignment using the tuned segmentation from proto_align ----
def build():
    import io, contextlib
    src=open('/tmp/opencode/work/proto_align.py').read()
    core=src.split("# ---------- 2) line boundaries inside a block ----------")[0]
    ns={}
    with contextlib.redirect_stdout(io.StringIO()): exec(core, ns)
    notes=ns['notes']; blocks=ns['blocks']; L=ns['L']; comp=ns['comp']
    WR, WG = 0.45, 7.0
    def split_lines(ons,offs,line_sylls,r=None):
        Nn=len(ons); Ln=len(line_sylls); r = r or Nn/sum(line_sylls)
        def gb(j): return ons[j]-offs[j-1]
        INF=1e18
        dp=[[INF]*(Nn+1) for _ in range(Ln+1)]; back=[[0]*(Nn+1) for _ in range(Ln+1)]
        dp[0][0]=0.0
        for l in range(1,Ln+1):
            exp=r*line_sylls[l-1]
            for i in range(l, Nn-(Ln-l)+1):
                best=INF; bj=0
                for j in range(l-1,i):
                    if dp[l-1][j]>=INF: continue
                    c=WR*(i-j-exp)**2
                    if j>0:
                        gp=gb(j); c-=WG*min(gp,1.6)
                        if gp<0.05: c+=2.0
                    if dp[l-1][j]+c<best: best=dp[l-1][j]+c; bj=j
                dp[l][i]=best; back[l][i]=bj
        ends=[]; i=Nn
        for l in range(Ln,0,-1):
            j=back[l][i]; ends.append((j,i)); i=j
        return ends[::-1]
    for b,(i0,j0) in enumerate(comp):
        idxs=blocks[b]; ons=[notes[k][0] for k in idxs]; offs=[notes[k][1] for k in idxs]
        lmeta=[(L['sections'][k]['label'],li,l) for k in range(i0,j0+1) for li,l in enumerate(L['sections'][k]['lines'])]
        spans=split_lines(ons,offs,[l['n_syllables'] for _,_,l in lmeta])
        for (a,z),(label,li,l) in zip(spans,lmeta):
            # build syllable pieces for the line
            words=[]; prev_last=None
            for wi,w in enumerate(l['words']):
                pieces=syllabify(w['text'])
                if wi>0 and pieces and not (any(c in VOWELS for c in pieces[0]) or pieces[0].startswith(MADDA)):
                    # merge initial sakin piece(s) into previous syllable
                    k=0
                    while k<len(pieces) and not (any(c in VOWELS for c in pieces[k]) or pieces[k].startswith(MADDA)):
                        k+=1
                    if prev_last is not None and k>0:
                        prev_last['text'] += ''.join(pieces[:k])
                        pieces=pieces[k:]
                ws=[{'text':p} for p in pieces]
                words.append({'text':w['text'],'syllables':ws,'syl':pieces})
                if ws: prev_last=ws[-1]
            # assert counts
            got=sum(len(w['syllables']) for w in words)
            assert got==l['n_syllables'], (got,l['n_syllables'],l['text'],[ (w['text'],w['syllables']) for w in words])
            lons=ons[a:z]; loffs=offs[a:z]
            syl_spans=align_line(lons,loffs,[{'text':w['text'],'syllables':w['syllables']} for w in words])
            # word times
            acc=0; wtimes=[]
            for w in words:
                s0=acc; s1=acc+len(w['syllables']); acc=s1
                wtimes.append({'text':w['text'],'start':lons[syl_spans[s0][0]],'end':loffs[syl_spans[s1-1][1]-1],
                               'start_note':syl_spans[s0][0],'end_note':syl_spans[s1-1][1]-1,
                               'syls':[(w['syllables'][k]['text'], lons[syl_spans[s0+k][0]], loffs[syl_spans[s0+k][1]-1], syl_spans[s0+k][1]-syl_spans[s0+k][0]) for k in range(len(w['syllables']))]})
            yield {'label':label,'line_in_sec':li+1,'text':l['text'],'onset':lons[0],'offset':loffs[-1],'words':wtimes,
                   'notes':(idxs[a],idxs[z-1]),'block':b}

if __name__=='__main__':
    lines=list(build())
    print('aligned lines:',len(lines))
    for li,l in enumerate(lines):
        print(f"\n[{li:2d}] {l['label']} L{l['line_in_sec']} {l['onset']:.2f}-{l['offset']:.2f}  {l['text']}")
        for w in l['words']:
            print(f"     {w['start']:6.2f}-{w['end']:6.2f}  {w['text']:14s} syl={[ (s[0], round(s[1],2), round(s[2],2), s[3]) for s in w['syls']]}")
        if li>=2: break
