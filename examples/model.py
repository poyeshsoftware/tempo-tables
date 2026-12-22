"""Run from repo root. The position is Ke5, Pe4, Ke7 with either side moving."""
import numpy as np
import onnxruntime as rt
s=rt.InferenceSession('benchmark/pawn-race.onnx',providers=['CPUExecutionProvider'])
x=np.array([[4,3,4,4,4,6,t,2,1,3,3,1,0] for t in (0,1)],dtype=np.float32)
labels,probs=s.run(None,{s.get_inputs()[0].name:x})
for turn,label,score in zip(('White','Black'),labels,probs[:,1]):
    print(turn,'moves:', 'win' if label else 'draw','leaf win fraction',round(float(score),3))
