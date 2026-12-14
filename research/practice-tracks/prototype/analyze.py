"""Key (essentia, 3 profiles), tempo, chords (madmom CNN+CRF if available, else chroma templates)."""
import sys, json, numpy as np
path=sys.argv[1]
res={}
try:
    import essentia.standard as es
    audio=es.MonoLoader(filename=path, sampleRate=44100)()
    for prof in ['temperley','krumhansl','edma','bgate']:
        k,s,strength=es.KeyExtractor(profileType=prof)(audio)
        res[f'key_{prof}']=f'{k} {s} ({strength:.2f})'
    bpm,*_=es.RhythmExtractor2013(method='multifeature')(audio); res['bpm_essentia']=round(float(bpm),1)
except ImportError: pass
try:
    from madmom.audio.chroma import DeepChromaProcessor
    from madmom.features.chords import DeepChromaChordRecognitionProcessor, CNNChordFeatureProcessor, CRFChordRecognitionProcessor
    feats=CNNChordFeatureProcessor()(path); chords=CRFChordRecognitionProcessor()(feats)
    res['chords_madmom_cnn']=[(round(float(a),2),round(float(b),2),str(c)) for a,b,c in chords]
    dc=DeepChromaProcessor()(path); ch2=DeepChromaChordRecognitionProcessor()(dc)
    res['chords_madmom_deepchroma']=[(round(float(a),2),round(float(b),2),str(c)) for a,b,c in ch2]
    from madmom.features.beats import RNNBeatProcessor, DBNBeatTrackingProcessor
    beats=DBNBeatTrackingProcessor(fps=100)(RNNBeatProcessor()(path))
    res['bpm_madmom']=round(60/np.median(np.diff(beats)),1)
    from madmom.features.key import CNNKeyRecognitionProcessor, key_prediction_to_label
    res['key_madmom_cnn']=key_prediction_to_label(CNNKeyRecognitionProcessor()(path))
except ImportError as e: res['madmom']=f'unavailable: {e}'
print(json.dumps(res,indent=1))
