import sys,pickle,os,subprocess,io,json,numpy as np
from multiprocessing import Pool
D='/tmp/voice/x/vits-piper-it_IT-paola-medium/it_IT-paola-medium.onnx'
ITEMS=pickle.load(open('/tmp/b/items.pkl','rb'))
V=None
def init():
    global V
    import onnxruntime as o
    _I=o.InferenceSession
    def S(p,sess_options=None,**k):
        so=o.SessionOptions();so.intra_op_num_threads=1;so.inter_op_num_threads=1;return _I(p,sess_options=so,**k)
    o.InferenceSession=S
    import piper.voice as pv
    try:pv.onnxruntime.InferenceSession=S
    except Exception:pass
    V=pv.PiperVoice.load(D)
def one(i):
    fn=f'/tmp/b/mp3/{i}.mp3'
    from piper import SynthesisConfig as C
    p,ph,ls=ITEMS[i]
    it=isinstance(ph,str)
    a=[]
    seqs=V.phonemize(ph[3:]) if it else [ph]
    for s in seqs:
        r=V.phoneme_ids_to_audio(V.phonemes_to_ids(s),C(length_scale=ls,noise_scale=.45,noise_w_scale=.5));r=r[0] if isinstance(r,tuple) else r
        a.append(np.asarray(r,dtype=np.float32).reshape(-1))
    x=np.concatenate(a)
    if x.dtype!=np.float32:x=x.astype(np.float32)
    m=np.abs(x).max() or 1;x=x/m*.89
    k=np.where(np.abs(x)>.012)[0];x=x[max(0,k[0]-900):k[-1]+2600]
    x=np.concatenate([x,np.zeros(1500,dtype=np.float32)])
    subprocess.run(['ffmpeg','-loglevel','error','-y','-f','f32le','-ar','22050','-ac','1','-i','-','-c:a','libmp3lame','-b:a','40k','-write_xing','0','-id3v2_version','0',fn],input=x.tobytes(),check=True)
    return i,len(x)/22050,len(ph)
if __name__=='__main__':
    os.makedirs('/tmp/b/mp3',exist_ok=True);import time;t=time.time()
    ids=list(map(int,sys.argv[1:])) or range(len(ITEMS))
    with Pool(4,init) as p:r=list(p.imap_unordered(one,ids,chunksize=8))
    json.dump(sorted(r),open('/tmp/b/dur.json','w'));print(len(r),'audio s',sum(x[1] for x in r),'took',time.time()-t)
