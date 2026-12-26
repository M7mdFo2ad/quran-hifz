"""Shared by the build tools: text clean-up, speech recognition and cutting long verses where the sheikh pauses."""
import json,sys,subprocess,re,os,difflib,unicodedata,numpy as np,sherpa_onnx
WORK=os.environ.get('HIFZ_WORK','/tmp/hifz');SRC=WORK+'/src';OUT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)));SR=24000;MAX=16
def n(s):
    s=s.replace('ٰ','ا').replace('ٱ','ا');s=''.join(k for k in unicodedata.normalize('NFD',s) if not unicodedata.combining(k))
    for x,y in('ىي','ةه','ؤو','ئي'): s=s.replace(x,y)
    return re.sub('[^ب-غف-ي]','',s.replace('ا',''))
d=WORK+'/sherpa-onnx-whisper-base/base-'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='ar',num_threads=1)
def asr(y):
    y=np.interp(np.arange(0,len(y),SR/16000),np.arange(len(y)),y).astype(np.float32);o=''
    for k in range(0,len(y),16000*28):
        s=R.create_stream();s.accept_waveform(16000,y[k:k+16000*28]);R.decode_stream(s);o+=s.result.text
    return n(o)
def cut(H,W):
    """Where each part ends, in words. When he resumes, the sheikh often repeats the last words of the part before,
    so each part is matched to a stretch of words that may start before the previous part's end."""
    T=[n(q) for q in W];L=len(W);K=len(H)
    if K==1: return [0,L],[sim(H[0],''.join(T))]
    best={0:(0,[0],[])}
    for j in range(K):
        new={};memo={}
        for e in range(j+1,L-(K-1-j)+1):
            if j==K-1 and e<L: continue
            for p,(score,cs,fs) in best.items():
                if p>=e: continue
                bonus=.4 if e<L and re.search('[ۖ-ۜ]',W[e-1]) else 0
                for s in range(0 if j==0 else max(0,p-7),p+1):
                    if j==0 and s: continue
                    q=memo.get((s,e))
                    if q is None: q=memo[s,e]=sim(H[j],''.join(T[s:e]))
                    v=score+q*len(H[j])+bonus-.15*(p-s)
                    if e not in new or v>new[e][0]: new[e]=(v,cs+[e],fs+[q])
        best=new
    return best[L][1],best[L][2]
sim=lambda x,y:difflib.SequenceMatcher(None,x,y,autojunk=False).ratio()
def heard(f,pad=8000,last=None):
    """What speech recognition hears in a clip (only its last seconds if last is given), as plain text."""
    y=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
    if last: y=y[-int(16000*last):]
    z=np.zeros(pad,np.float32);s=R.create_stream();s.accept_waveform(16000,np.concatenate([z,y,z]));R.decode_stream(s);return s.result.text
clip=lambda c,v,p:f'{OUT}/audio/{c:03}/{v:03}-{p}.mp3'
