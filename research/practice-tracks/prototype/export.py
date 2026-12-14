"""Export: chord chart text, MusicXML (music21, with chord symbols), Guitar Pro 5 (PyGuitarPro) with a tab track."""
import sys, guitarpro as gp, music21 as m21
out=sys.argv[1]
chords=['Am','F','C','G','Am','F','C','G']
shapes={'Am':[0,1,2,2,0,None],'F':[1,1,2,3,3,1],'C':[0,1,0,2,3,None],'G':[3,0,0,0,2,3]}
# chord chart (cifra-style)
open(out+'.cifra.txt','w').write('Tom: Am   BPM: 100\n\n[Intro]\n'+'  '.join(f'{c:<4}' for c in chords)+'\n')
# MusicXML lead sheet
s=m21.stream.Score(); p=m21.stream.Part(); p.insert(0,m21.tempo.MetronomeMark(number=100)); p.insert(0,m21.key.Key('a'))
for c in chords:
    m=m21.stream.Measure(); m.insert(0,m21.harmony.ChordSymbol(c.replace('m','m') if c!='Am' else 'Am'))
    m.append(m21.note.Rest(quarterLength=4)); p.append(m)
s.insert(0,p); s.write('musicxml',fp=out+'.musicxml')
# Guitar Pro 5
song=gp.Song(); song.title='Test'; song.tempo=100
track=song.tracks[0]
for i,c in enumerate(chords):
    if i>0:
        h=gp.MeasureHeader(); h.number=i+1; h.start=song.measureHeaders[-1].start+song.measureHeaders[-1].length
        song.addMeasureHeader(h); track.measures.append(gp.Measure(track,h))
    voice=track.measures[i].voices[0]
    for b in range(4):
        beat=gp.Beat(voice, duration=gp.Duration(value=4), status=gp.BeatStatus.normal, start=track.measures[i].start+b*gp.Duration.quarterTime)
        for string,fret in enumerate(shapes[c],start=1):
            if fret is not None: beat.notes.append(gp.Note(beat,value=fret,string=string,type=gp.NoteType.normal))
        voice.beats.append(beat)
gp.write(song,out+'.gp5')
back=gp.parse(out+'.gp5'); print('gp5 roundtrip measures:',len(back.tracks[0].measures), 'beats in bar 1:',len(back.tracks[0].measures[0].voices[0].beats),'bar 2 beat 1 (string,fret):',[(n.string,n.value) for n in back.tracks[0].measures[1].voices[0].beats[0].notes])
