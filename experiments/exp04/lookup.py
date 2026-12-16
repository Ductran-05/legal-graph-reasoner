"""Chỉ truy xuất ứng viên. Không tự động LINK."""
from source import *
import os,numpy as np
os.environ['HF_HUB_OFFLINE']='1'
def encode(texts):
    import torch
    from transformers import AutoTokenizer,AutoModel
    meta=json.loads((here.parent/'exp03/metadata.json').read_text())
    args=dict(revision=meta['revision'],local_files_only=True)
    tok=AutoTokenizer.from_pretrained(meta['model'],**args)
    model=AutoModel.from_pretrained(meta['model'],**args).eval()
    torch.set_num_threads(5)
    with torch.inference_mode():
        x=model(**tok(texts,padding=True,return_tensors='pt')).last_hidden_state[:,0]
        return torch.nn.functional.normalize(x,dim=1).numpy()
def search(text,doc=None,k=5):
    n=norm(text)
    if not n:raise ValueError('Cần nhập tên')
    with np.load(here/'index.npz') as data:
        ids=data['ids'];names=data['names'];v=data['vectors'];docs=data['docs']
    exact=np.flatnonzero(names==n)
    if len(exact):
        selected=[i for i in exact if doc is None or str(doc) in docs[i].split(',')]
        if not selected:selected=list(exact)
        return dict(status='AMBIGUOUS' if len(selected)>1 else 'REVIEW_EXISTING',ids=ids[selected].tolist())
    s=v@encode([n])[0]
    return dict(status='REVIEW_NEIGHBORS',candidates=[(str(ids[i]),str(names[i]),round(float(s[i]),5)) for i in np.argsort(-s,kind='stable')[:k]])
if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser()
    p.add_argument('term');p.add_argument('--doc',type=int,choices=range(1,11))
    args=p.parse_args()
    print(json.dumps(search(args.term,args.doc),ensure_ascii=False,indent=2))
