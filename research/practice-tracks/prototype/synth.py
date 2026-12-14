"""Synthesize a test song: Am-F-C-G in A minor, 100 bpm, 2 bars each chord x2.
Plucked guitar chords (Karplus-Strong), bass, a sine 'vocal' melody, simple drums.
Writes mix + ground-truth stems."""
import numpy as np, soundfile as sf, sys
sr=44100; bpm=100; beat=60/bpm
rng=np.random.default_rng(0)
def ks(freq,dur,decay=0.996):
    n=int(sr*dur); p=int(sr/freq); buf=rng.uniform(-1,1,p); out=np.zeros(n)
    for i in range(n):
        out[i]=buf[i%p]; buf[i%p]=decay*0.5*(buf[i%p]+buf[(i+1)%p])
    return out
def midi2f(m): return 440*2**((m-69)/12)
# guitar voicings (open chords), midi numbers low->high
chords={'Am':[45,52,57,60,64],'F':[41,48,53,57,60,65],'C':[48,52,55,60,64],'G':[43,47,50,55,59,67]}
prog=['Am','F','C','G']*2
bar=4*beat; total=len(prog)*bar
N=int(sr*(total+1))
gtr=np.zeros(N); bass=np.zeros(N); voc=np.zeros(N); drm=np.zeros(N)
melody={'Am':[69,72,71,69],'F':[69,65,67,69],'C':[67,64,67,72],'G':[71,67,74,71]}
for ci,c in enumerate(prog):
    t0=ci*bar
    for b in range(4):  # strum each beat
        for k,m in enumerate(chords[c]):
            s=int(sr*(t0+b*beat+k*0.012)); x=ks(midi2f(m),beat*0.95)*0.25
            gtr[s:s+len(x)]+=x
        # bass root
        s=int(sr*(t0+b*beat)); root=chords[c][0]-12 if chords[c][0]>44 else chords[c][0]
        x=ks(midi2f(root),beat*0.9,0.998)*0.6; bass[s:s+len(x)]+=x
        # vocal sine with vibrato
        f=midi2f(melody[c][b]); n=int(sr*beat*0.9); t=np.arange(n)/sr
        env=np.minimum(1,t*20)*np.minimum(1,(beat*0.9-t)*20)
        v=0.2*env*np.sin(2*np.pi*f*t+0.3*np.sin(2*np.pi*5.5*t))
        v+=0.05*env*np.sin(4*np.pi*f*t); s=int(sr*(t0+b*beat)); voc[s:s+n]+=v
        # drums: kick on 1,3 snare(noise) on 2,4
        n=int(sr*0.15); t=np.arange(n)/sr
        if b%2==0: d=0.8*np.sin(2*np.pi*(60+80*np.exp(-t*40))*t)*np.exp(-t*25)
        else: d=0.3*rng.uniform(-1,1,n)*np.exp(-t*30)
        drm[s:s+n]+=d
out=sys.argv[1]
mix=gtr+bass+voc+drm; mix/=np.abs(mix).max()*1.1
for name,x in [('mix',mix),('gt_guitar',gtr),('gt_bass',bass),('gt_vocals',voc),('gt_drums',drm)]:
    sf.write(f'{out}/{name}.wav',x.astype(np.float32),sr)
print('duration',total,'s; progression',prog)
