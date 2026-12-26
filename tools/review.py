"""Prints what speech recognition hears in the parts whose match is weak, beside the text given to them."""
import re,sys,subprocess,numpy as np,sherpa_onnx
d='/tmp/w/sherpa-onnx-whisper-base/base-'
R=sherpa_onnx.OfflineRecognizer.from_whisper(encoder=d+'encoder.int8.onnx',decoder=d+'decoder.int8.onnx',tokens=d+'tokens.txt',language='ar',num_threads=1)
for l in open('/home/claude/build.log'):
    m=re.match(r'(\d+):(\d+) (\d)/(\d) ([\d.]+)s sim=([\d.]+)(?:  <<CHECK)? (.*)',l)
    if m and float(m[6])<float(sys.argv[1]):
        x=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f'audio/{int(m[1]):03}/{int(m[2]):03}-{m[3]}.mp3','-ar','16000','-ac','1','-f','f32le','-'],capture_output=True).stdout,np.float32)
        s=R.create_stream();s.accept_waveform(16000,x);R.decode_stream(s);print(m[1],m[2],m[3],m[4],m[5],m[6],m[7],'\n    HEARD:',s.result.text)
