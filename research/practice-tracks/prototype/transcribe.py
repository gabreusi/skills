"""basic-pitch audio->notes, then naive fret assignment (standard tuning, min-movement DP) -> ASCII tab + MIDI."""
import sys, numpy as np
from basic_pitch.inference import predict
from basic_pitch import ICASSP_2022_MODEL_PATH
path, out = sys.argv[1], sys.argv[2]
model_output, midi, notes = predict(path, ICASSP_2022_MODEL_PATH, onset_threshold=0.6, frame_threshold=0.4, minimum_note_length=80)
midi.write(out+'.mid')
notes=sorted([(float(s),float(e),int(p)) for s,e,p,a,_ in notes])
print(len(notes),'notes; pitch range',min(n[2] for n in notes),max(n[2] for n in notes))
TUNING=[64,59,55,50,45,40]  # e B G D A E (string 1..6)
def positions(p): return [(s,p-t) for s,t in enumerate(TUNING) if 0<=p-t<=19]
# group near-simultaneous onsets (chords) within 40ms
groups=[]
for n in notes:
    if groups and n[0]-groups[-1][0][0]<0.04: groups[-1].append(n)
    else: groups.append([n])
import itertools
def best_shape(pitches, prev_fret):
    cands=[]
    for combo in itertools.product(*[positions(p) for p in pitches]):
        strings=[s for s,f in combo]
        if len(set(strings))<len(strings): continue
        frets=[f for s,f in combo if f>0]
        span=(max(frets)-min(frets)) if frets else 0
        if span>4: continue
        centre=np.mean(frets) if frets else 0
        cands.append((span+0.3*abs(centre-prev_fret)+0.05*sum(frets), combo))
    return min(cands)[1] if cands else None
prev=2; cols=[]
for g in groups:
    ps=sorted(set(n[2] for n in g))[:6]
    shape=None
    while ps and shape is None:
        shape=best_shape(ps,prev)
        if shape is None: ps=ps[1:]  # drop lowest note that can't fit
    if not shape: continue
    fr=[f for s,f in shape if f>0]; prev=np.mean(fr) if fr else prev
    col=['-']*6
    for s,f in shape: col[s]=str(f)
    cols.append((g[0][0],col))
names='eBGDAE'
lines=[]
for i in range(0,len(cols),24):
    chunk=cols[i:i+24]
    for s in range(6):
        lines.append(names[s]+'|'+''.join(c[1][s].ljust(3,'-') for c in chunk)+'|')
    lines.append('')
open(out+'.tab.txt','w').write('\n'.join(lines))
print('\n'.join(lines[:14]))
