#!/bin/bash
# Downloads what the build tools need into $HIFZ_WORK (default /tmp/hifz)
set -e
W=${HIFZ_WORK:-/tmp/hifz}; mkdir -p $W; cd $W
python3 -c "import sherpa_onnx,numpy" 2>/dev/null || pip install -q --break-system-packages sherpa-onnx numpy
which ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
Q=https://raw.githubusercontent.com/fawazahmed0/quran-api/1
[ -s info.json ] || curl -sfL $Q/info.json -o info.json
[ -s uthmani.json ] || curl -sfL $Q/editions/ara-quranuthmanihaf.json -o uthmani.json
[ -s package/dist/quran.json ] || { npm pack quran-json@3.1.2 >/dev/null 2>&1; tar xzf quran-json-3.1.2.tgz; }
[ -s sherpa-onnx-whisper-base/base-tokens.txt ] || { curl -sfL https://github.com/k2-fsa/sherpa-onnx/releases/download/asr-models/sherpa-onnx-whisper-base.tar.bz2 -o w.tbz; tar xjf w.tbz; }
[ -d src/.git ] || git clone -q --depth 1 --filter=blob:none --no-checkout https://github.com/Raf0707/q7h_husary_muallim src
echo setup ok; ls $W
