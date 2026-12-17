from common import *
import os
os.environ['HF_HUB_OFFLINE']='1'
import numpy as np
sys.path.insert(0,str(root.parent/'exp04'))
from lookup import encode
reg=load('registry.json')
inputs=load('input.json')
terms=[(k,t) for k,v in reg.items() for t in v['terms']]
texts=[norm(t) for _,t in terms]+[norm(t) for t,_ in inputs.values()]
vectors=np.concatenate([encode(texts[n:n+12]) for n in range(0,len(texts),12)])
sim=vectors[len(terms):]@vectors[:len(terms)].T
out={}
for (i,(text,ctx)),row in zip(inputs.items(),sim):
    scores={}
    for (k,term),val in zip(terms,row):
        scores[k]=max(scores.get(k,-2),1.0 if norm(term)==norm(text) else round(float(val),5))
    out[i]=sorted(scores.items(),key=lambda x:-x[1])[:5]
save('neighbors.json',out)
