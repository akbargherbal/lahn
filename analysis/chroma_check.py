import librosa, numpy as np, pickle, json, collections, sys, time
with open('/content/177_abc_lyrics_dataset_enriched.pkl','rb') as f: df=pickle.load(f)
names=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B']
TP={'Ajam':[0,2,4,5,7,9,11],'Nahawand':[0,2,3,5,7,8,10],'Kurd':[0,1,3,5,7,8,10],'Hijaz':[0,1,4,5,7,8,10]}
rows={0:'Ajam/e42095b4-fe57-4816-90a8-b74d029b4d1d',43:'Hijaz/100eb2ec-8574-43b7-9067-4bc816d28f50',92:'Kurd/cd3dd7eb-233f-4c99-86b9-4453cc1d1d1a',135:'Nahawand/2701b683-9a51-4512-aaf3-d269235d83de',106:'Kurd/982e3dca-3146-43b6-9c73-e2a810c128a6'}
out={}
for i,rel in rows.items():
    t0=time.time(); r=df.loc[i]
    y,sr=librosa.load(f'audio/{rel}.mp3', sr=22050, mono=True)
    yh=librosa.effects.harmonic(y, margin=1.0)
    C=np.abs(librosa.cqt(yh, sr=sr, hop_length=512, fmin=librosa.note_to_hz('C2'), n_bins=252, bins_per_octave=36))
    nb=C.shape[0]; sem=np.round(np.arange(nb)/3).astype(int); pc=sem%12
    e=(C**2).sum(axis=1)
    pcE=np.array([e[pc==j].sum() for j in range(12)]); pcE/=pcE.sum()
    # fit templates
    fits=[]
    for nm,deg in TP.items():
        t=np.zeros(12); t[deg]=1.0; t/=np.linalg.norm(t)
        for ton in range(12):
            v=np.roll(t,ton); fits.append((float((pcE@v)/(np.linalg.norm(pcE)+1e-12)),nm,ton))
    fits.sort(reverse=True)
    # transcribed key
    key=r['score_key'][0][2] if r['score_key'] else None
    # tonic from key name
    kt=key.split(':')[0] if key else None
    tonic=names.index(kt) if kt in names else None
    relpc = (np.arange(12)-tonic)%12 if tonic is not None else None
    prof={int(relpc[j]): round(float(pcE[j])*100,1) for j in range(12)} if tonic is not None else {}
    # transcription pc profile relative to tonic
    h=np.zeros(12)
    for s,e2,p in r['score_melody_vocal']: h[int(round(p))%12]+=max(0.02,min(e2-s,2))
    h/=h.sum(); prof_t={int(relpc[j]): round(float(h[j])*100,1) for j in range(12)} if tonic is not None else {}
    # chords summary
    chq=collections.Counter(c[2].split(':')[1] if ':' in c[2] else '?' for c in r['score_chords']).most_common(3)
    out[i]=dict(label=r['maqam'], key=key, audio_pc_pct={names[j]:round(float(pcE[j])*100,1) for j in range(12)},
                audio_fit_top3=[(nm,names[ton],round(s,3)) for s,nm,ton in fits[:3]],
                audio_rel_tonic=prof, trans_rel_tonic=prof_t, chord_quals=chq)
    print(f"row {i:3d} label {r['maqam']:8s} trans_key {key:8s} ({time.time()-t0:.0f}s)")
    print('   audio top pcs:', [(names[j],round(float(pcE[j])*100,1)) for j in np.argsort(pcE)[::-1][:6]])
    print('   audio fits   :', [(nm,tn,s) for nm,tn,s in out[i]['audio_fit_top3']])
    print('   relative to transcribed tonic (0=tonic, 3=minor3, 4=major3, 1=b2, 2=major2, 8=minor6, 9=major6):')
    print('     audio:', {k:prof[k] for k in [0,1,2,3,4,5,7,8,9,10,11] if k in prof})
    print('     trans:', {k:prof_t[k] for k in [0,1,2,3,4,5,7,8,9,10,11] if k in prof_t})
    print('   chords:', chq)
json.dump(out,open('chroma_check.json','w'),ensure_ascii=False,indent=1)
