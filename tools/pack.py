"""Pack variable length, little-endian probabilities. No third-party dependencies."""
import csv, struct, math
from pathlib import Path
seen=set()
with open('finish.csv') as rows, open('site/bear.bin','wb') as out:
    table=csv.reader(rows)
    assert next(table)==['board_id']+['turn_'+str(i) for i in range(1,31)]
    for key,*fields in table:
        k=int(key)
        counts=[(k>>(4*i))&15 for i in range(6)]
        assert 0<k<16**6 and sum(counts)<=15 and k not in seen
        seen.add(k)
        values=list(map(float,fields))
        assert len(values)==30 and all(v>=0 for v in values) and abs(sum(values)-1)<1e-12
        while values[-1]==0: values.pop()
        out.write(struct.pack('<IB'+'d'*len(values),k,len(values),*values))
assert len(seen)==math.comb(21,6)-1
print(len(seen),'boards validated')
