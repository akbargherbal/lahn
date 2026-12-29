import re, json, sys, statistics as st
from collections import Counter

TOKEN_RE = re.compile(r'((?:Z|z|x)\d*)|((?:\^+|_+|=)?)([A-Ga-g][,\']*)(\d*)(-?)')
STEP = {'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}

def parse(path):
    text = open(path, encoding='utf-8').read().splitlines()
    Lden = 16; meter = 4.0; bpm=None
    voice=None; section=None
    events = {'Vocal': [], 'Ins': []}
    clock = {'Vocal': 0.0, 'Ins': 0.0}
    tie_open = {'Vocal': False, 'Ins': False}
    for raw in text:
        line = raw.strip()
        if not line: continue
        if line.startswith('%'):
            section = line[1:].strip().split()[0]; continue
        if line.startswith('L:'):
            Lden = int(line.split('/')[1]); continue
        if line.startswith('M:'):
            a,b = line[2:].split('/'); meter = 4.0*int(a)/int(b); continue
        if line.startswith('Q:'):
            m = re.search(r'=\s*(\d+)', line)
            if m: bpm = int(m.group(1))
            continue
        if line.startswith('V:'):
            name = line[2:].strip()
            if name.startswith('Vocal'): voice='Vocal'
            elif name.startswith('Ins'): voice='Ins'
            else: voice=name
            continue
        if voice is None or line[0].isalpha() and ':' in line[:3]: continue
        for bar_part in line.split('|'):
            bar_part = bar_part.strip()
            if not bar_part: continue
            for m in TOKEN_RE.finditer(bar_part):
                tok = m.group(0)
                if m.group(1) is not None:
                    digits = re.search(r'\d+', tok)
                    n = int(digits.group()) if digits else 1
                    dur = n*meter if tok[0]=='Z' else n*4.0/Lden
                    events[voice].append(dict(section=section, kind='rest', dur=dur, midi=None, start=clock[voice]))
                    clock[voice] += dur
                    tie_open[voice] = False
                else:
                    acc, name, num, tie = m.group(2), m.group(3), m.group(4), m.group(5)
                    dur = (int(num) if num else 1)*4.0/Lden
                    letter = name[0].upper(); is_lower = name[0].islower()
                    base = 60 + (12 if is_lower else 0) + 12*name.count("'") - 12*name.count(',')
                    midi = base + STEP[letter]
                    if acc.startswith('^'): midi += len(acc)
                    elif acc.startswith('_'): midi -= len(acc)
                    if tie_open[voice] and events[voice] and events[voice][-1]['kind']=='note' and events[voice][-1]['midi']==midi:
                        events[voice][-1]['dur'] += dur
                        events[voice][-1]['end'] = clock[voice] + dur
                    else:
                        events[voice].append(dict(section=section, kind='note', dur=dur, midi=midi, start=clock[voice]))
                        events[voice][-1]['end'] = clock[voice] + dur
                    clock[voice] += dur
                    tie_open[voice] = bool(tie)
    return dict(L=Lden, meter=meter, bpm=bpm, events=events, dur=clock)

def analyze(path, name):
    p = parse(path); ev = p['events']
    out = {'name': name, 'bpm': p['bpm'], 'dur_beats': p['dur']['Vocal']}
    grid = 0.125
    nT = int(max(p['dur'].values())/grid)+1
    active = {}
    for v in ['Vocal','Ins']:
        act = [0]*nT
        for x in ev[v]:
            if x['kind']=='note':
                a=int(x['start']/grid); b=int(x['end']/grid)
                for i in range(a, min(b,nT)): act[i]=1
        active[v]=act
    vact = sum(active['Vocal']); iact = sum(active['Ins'])
    both = sum(1 for a,b in zip(active['Vocal'],active['Ins']) if a and b)
    ins_during_vocal = sum(1 for a,b in zip(active['Vocal'],active['Ins']) if a and b)
    ins_during_vocal_rest = sum(1 for a,b in zip(active['Vocal'],active['Ins']) if (not a) and b)
    out['vocal_time_share']=round(vact/nT,3); out['ins_time_share']=round(iact/nT,3)
    out['ins_while_vocal_share']=round(ins_during_vocal/iact,2) if iact else 0
    out['ins_during_vocal_rest_share']=round(ins_during_vocal_rest/iact,2) if iact else 0
    for v in ['Vocal','Ins']:
        e = ev[v]
        ns = [x for x in e if x['kind']=='note']
        total_dur = sum(x['dur'] for x in e) or 1
        rest_dur = sum(x['dur'] for x in e if x['kind']=='rest')
        mid = [x['midi'] for x in ns]
        ivs = [b-a for a,b in zip(mid, mid[1:])]
        durs = [x['dur'] for x in ns]
        phrases=[]; cur=[]
        for x in e:
            if x['kind']=='note': cur.append(x)
            else:
                if x['dur'] >= 1.0 and cur:
                    phrases.append(cur); cur=[]
        if cur: phrases.append(cur)
        def ng(seq,n): return [tuple(seq[i:i+n]) for i in range(len(seq)-n+1)]
        g3 = ng(ivs,3); g4 = ng(ivs,4)
        neigh = sum(1 for a,b in zip(ivs,ivs[1:]) if b==-a and a!=0)
        # sections aggregated by label
        secs = []
        for x in e:
            if x['section'] and x['section'] not in secs: secs.append(x['section'])
        sec_stat = {}
        for s in secs:
            se = [x for x in e if x['section']==s]
            sn = [x for x in se if x['kind']=='note']
            sd = sum(x['dur'] for x in se)
            sr = sum(x['dur'] for x in se if x['kind']=='rest')
            sec_stat[s] = dict(notes=len(sn), dur=round(sd,1), rest_share=round(sr/sd,2) if sd else 0,
                               med_midi=round(st.median([x['midi'] for x in sn]),1) if sn else None,
                               n_phr=sum(1 for i,x in enumerate(se) if x['kind']=='note' and (i==0 or se[i-1]['kind']=='rest' and se[i-1]['dur']>=1.0)))
        dc = Counter(round(d,3) for d in durs)
        # phrase endings vs starts, relative to median
        end_long = sum(1 for ph in phrases if ph[-1]['dur'] >= 1.0 and ph[-1]['dur'] > st.median([x['dur'] for x in ph]))
        out[v] = dict(
            notes=len(ns), total_beats=round(total_dur,1), rest_share=round(rest_dur/total_dur,3),
            midi_min=min(mid) if mid else None, midi_max=max(mid) if mid else None,
            midi_med=round(st.median(mid),1) if mid else None,
            range=(max(mid)-min(mid)) if mid else None,
            distinct_pitches=len(set(mid)), distinct_pc=len(set(m%12 for m in mid)),
            repeat_share=round(sum(1 for i in ivs if i==0)/len(ivs),2) if ivs else 0,
            step_share=round(sum(1 for i in ivs if 0<abs(i)<=2)/len(ivs),2) if ivs else 0,
            third_share=round(sum(1 for i in ivs if 3<=abs(i)<=4)/len(ivs),2) if ivs else 0,
            leap_share=round(sum(1 for i in ivs if abs(i)>=5)/len(ivs),2) if ivs else 0,
            max_leap=max([abs(i) for i in ivs], default=0),
            avg_abs_int=round(st.mean([abs(i) for i in ivs]),2) if ivs else 0,
            n_phrases=len(phrases),
            notes_per_phrase=round(len(ns)/len(phrases),1) if phrases else 0,
            end_long_share=round(end_long/len(phrases),2) if phrases else 0,
            last_note_med=round(st.median([ph[-1]['dur'] for ph in phrases]),2) if phrases else 0,
            med_dur=round(st.median(durs),2) if durs else 0,
            short_dur_share=round(sum(1 for d in durs if d<=0.25)/len(durs),2) if durs else 0,
            long_dur_share=round(sum(1 for d in durs if d>=2)/len(durs),2) if durs else 0,
            n_dur_values=len(dc),
            neighbor_motif_share=round(neigh/len(ivs),2) if ivs else 0,
            g3_repeat_share=round(1-len(set(g3))/len(g3),2) if g3 else 0,
            g4_repeat_share=round(1-len(set(g4))/len(g4),2) if g4 else 0,
            top_g3=[(' '.join(map(str,k)),c) for k,c in Counter(g3).most_common(3)],
            sections=sec_stat,
        )
    return out

if __name__=='__main__':
    files = {'REF': sys.argv[1], 'dsl_03': sys.argv[2], 'dsl_04': sys.argv[3]}
    res = {k: analyze(v,k) for k,v in files.items()}
    json.dump(res, open('/tmp/opencode/v0120/features.json','w'), indent=1, ensure_ascii=False)
    keys = ['notes','range','midi_max','midi_med','distinct_pitches','repeat_share','step_share','third_share','leap_share','max_leap','avg_abs_int',
            'n_phrases','notes_per_phrase','end_long_share','last_note_med','med_dur','short_dur_share','long_dur_share','neighbor_motif_share',
            'g3_repeat_share','g4_repeat_share','rest_share','n_dur_values']
    for v in ['Vocal','Ins']:
        print('\n###',v)
        print('metric'.ljust(22), *[k.rjust(10) for k in files])
        for k in keys:
            print(k.ljust(22), *[str(res[f][v][k]).rjust(10) for f in files])
    print('\nTimeline:', {k:{kk:res[k][kk] for kk in ['bpm','dur_beats','vocal_time_share','ins_time_share','ins_while_vocal_share','ins_during_vocal_rest_share']} for k in files})
    for k in files:
        print('\n--', k, 'vocal sections')
        for s,d in res[k]['Vocal']['sections'].items(): print(' ',s,d)
