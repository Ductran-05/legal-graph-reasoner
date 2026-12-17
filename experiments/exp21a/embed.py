"""Mã hoá ngoại tuyến. Không dùng nhãn để tạo văn bản."""
import os,json,hashlib
from pathlib import Path
from collections import defaultdict
os.environ.update(HF_HUB_OFFLINE='1',TOKENIZERS_PARALLELISM='false')
import numpy as np
root=Path(__file__).resolve().parent
def read(p):return json.loads((root/p).read_text())
def save(p,x):(root/p).write_text(json.dumps(x,indent=2,ensure_ascii=False)+'\n')
meta=read('../exp03/metadata.json')
cases=read('../exp20/cases.json')
def inputs():
    questions=read('../exp18/questions.json')
    units=read('../exp12/layer1.json')['units']
    graph=read('../exp17/layer2.json')['nodes']
    concepts=read('../exp17/concepts.json')
    names=defaultdict(list)
    for cid,node in graph.items():
        for a in {m['unit'].split('.')[0] for m in node['mentions']}:
            names[a].append(concepts[cid]['name'])
    texts={'q/'+i:questions[i]['question'].strip() for i in cases}
    groups={}
    for a in sorted(set().union(*(c['union'] for c in cases.values()))):
        chunks=defaultdict(list)
        for k,v in units.items():
            if k.split('.')[0]!=a or v['retired']:continue
            key='.'.join(k.split('.')[:2])
            chunks[key].append(v['text'])
        title=' '.join(chunks.pop(a))
        assert title
        texts['title/'+a]=title
        texts['full/'+a]=' '.join([title]+[s for vals in chunks.values() for s in vals])
        groups[a]=[]
        for k,vals in chunks.items():
            texts['clause/'+k]=' '.join([title]+vals)
            groups[a].append('clause/'+k)
        if names[a]:texts['concept/'+a]=' ; '.join(dict.fromkeys(names[a]))
    return texts,groups

def fingerprint(texts):
    return hashlib.sha256(json.dumps([meta,texts,384],ensure_ascii=False).encode()).hexdigest()

def run():
    import torch,transformers
    from transformers import AutoTokenizer,AutoModel
    texts,groups=inputs()
    args=dict(revision=meta['revision'],local_files_only=True)
    tok=AutoTokenizer.from_pretrained(meta['model'],**args)
    device=os.getenv('DEVICE','mps' if torch.backends.mps.is_available() else 'cpu')
    torch.set_num_threads(5)
    model=AutoModel.from_pretrained(meta['model'],**args).eval().to(device)
    print(device,len(texts),model.config.max_position_embeddings,flush=True)
    jobs=[]
    for k,t in texts.items():
        ids=tok.encode(t,add_special_tokens=False)
        assert ids
        for j in range(0,len(ids),384):
            jobs.append((k,tok.build_inputs_with_special_tokens(ids[j:j+384])))
    jobs.sort(key=lambda x:len(x[1]))
    print('windows',len(jobs),flush=True)
    parts=defaultdict(list)
    with torch.inference_mode():
        for j in range(0,len(jobs),12):
            batch=jobs[j:j+12]
            x=tok.pad([{'input_ids':ids} for k,ids in batch],padding=True,return_tensors='pt').to(device)
            vec=torch.nn.functional.normalize(model(**x).last_hidden_state[:,0].float(),dim=1).cpu().numpy()
            for (k,_),v in zip(batch,vec):parts[k].append(v)
            if j%120==0:print(j,flush=True)
    matrix=np.stack([np.mean(parts[k],axis=0) for k in texts])
    matrix/=np.linalg.norm(matrix,axis=1,keepdims=True)
    assert np.isfinite(matrix).all()
    np.savez(root/'vectors.npz',keys=list(texts),vectors=matrix,sha=fingerprint(texts))
    save('metadata.json',dict(model=meta['model'],revision=meta['revision'],device=device,
        transformers=transformers.__version__,torch=str(torch.__version__),sha=fingerprint(texts),
        windows=len(jobs),texts=len(texts),articles=len(groups),concept_articles=sum(k.startswith('concept/') for k in texts)))
if __name__=='__main__':run()
