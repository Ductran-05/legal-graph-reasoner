"""Sinh vector và tính cosine cục bộ, không gộp ID."""
import os
os.environ['HF_HUB_OFFLINE']='1'
os.environ['TRANSFORMERS_OFFLINE']='1'
from pathlib import Path
import csv,json,hashlib
import torch, transformers, numpy as np
from transformers import AutoTokenizer,AutoModel
base=Path(__file__).resolve().parent
src=base.parent/'exp02/adjudication/shortlist.csv'
with src.open(encoding='utf-8-sig') as f: rows=list(csv.reader(f))[1:]
names=[r[0] for r in rows]
assert len(set(names))==len(names)==746
model_name='AITeamVN/Vietnamese_Embedding_v2'
rev='18b44161e041bf1d3a333ab5144b5b7b93f914d2'
tokenizer=AutoTokenizer.from_pretrained(model_name,revision=rev,local_files_only=True)
model=AutoModel.from_pretrained(model_name,revision=rev,local_files_only=True).eval()
torch.set_num_threads(5)
vectors=[]
with torch.inference_mode():
    for i in range(0,len(rows),24):
        tokens=tokenizer(names[i:i+24],padding=True,return_tensors='pt')
        x=model(**tokens).last_hidden_state[:,0]
        vectors.append(torch.nn.functional.normalize(x,dim=1).cpu().numpy())
v=np.concatenate(vectors)
m=v@v.T
assert np.allclose(np.diag(m),1,atol=1e-5) and np.allclose(m,m.T,atol=1e-5)
np.savez_compressed(base/'vectors.npz',names=np.array(names),vectors=v,cosine=m)
(base/'metadata.json').write_text(json.dumps(dict(model=model_name,revision=rev,torch=torch.__version__,transformers=transformers.__version__,numpy=np.__version__,sha256=hashlib.sha256(src.read_bytes()).hexdigest(),shape=v.shape),indent=2))
print(v.shape)
