"""Reproduce the held-file benchmark and check the exported model."""
import json, csv, gzip, io
from pathlib import Path
import numpy as np
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, balanced_accuracy_score, brier_score_loss, confusion_matrix
import onnxruntime as rt
from skl2onnx import to_onnx

D=Path('benchmark')
table=np.fromfile('site/kpk.bin',dtype=np.uint8)
i=np.flatnonzero(table<2)
p,w,b,t=i//8192+8,i//128%64,i//2%64,i%2
def distance(a,b):
    return np.maximum(np.abs(a%8-b%8),np.abs(a//8-b//8))
target=56+p%8
names='pawn_file pawn_rank white_file white_rank black_file black_rank black_moves kings_distance white_to_pawn black_to_pawn white_to_goal black_to_goal rook_pawn'.split()
X=np.column_stack([p%8,p//8,w%8,w//8,b%8,b//8,t,distance(w,b),distance(w,p),distance(b,p),distance(w,target),distance(b,target),(p%8==0)|(p%8==7)]).astype('float32')
y=table[i]
test=np.isin(p%8,[2,5])
with open(D/'positions.csv.gz','wb') as raw, gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0) as zipped, io.TextIOWrapper(zipped) as f:
    writer=csv.writer(f,lineterminator='\n')
    writer.writerow([*names,'win'])
    writer.writerows(np.column_stack([X,y]).astype('int8').tolist())
clf=DecisionTreeClassifier(max_depth=14,min_samples_leaf=15,random_state=37)
clf.fit(X[~test],y[~test])
model=to_onnx(clf,X[:1],target_opset=17,options={id(clf):{'zipmap':False}})
path=D/'pawn-race.onnx'
path.write_bytes(model.SerializeToString())
runtime=rt.InferenceSession(str(path),providers=['CPUExecutionProvider'])
label,prob=runtime.run(None,{runtime.get_inputs()[0].name:X})
assert np.array_equal(label,clf.predict(X))
assert np.max(np.abs(prob-clf.predict_proba(X)))<1e-6
def score(mask):
    return dict(n=int(mask.sum()),accuracy=accuracy_score(y[mask],label[mask]),
                balanced_accuracy=balanced_accuracy_score(y[mask],label[mask]),
                brier=brier_score_loss(y[mask],prob[mask,1]),
                confusion=confusion_matrix(y[mask],label[mask]).tolist())
result={'features':names,'training':score(~test),'held_out':score(test),
        'always_win_accuracy':float(y[test].mean()),'white_moves':score(test&(t==0)),
        'black_moves':score(test&(t==1))}
(D/'metrics.json').write_text(json.dumps(result,indent=2)+'\n')
print(result)
