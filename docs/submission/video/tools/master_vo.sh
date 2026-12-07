#!/usr/bin/env bash
# Studio-style mastering for FIFA's VO takes (S01.wav ... S22.wav) before assemble_video.py.
# usage: tools/master_vo.sh <in_dir> <out_dir>
#  1) trim lead/tail silence and shorten pauses > 0.75 s to 0.45 s
#  2) high-pass 85 Hz, FFT denoise, -2.5 dB @220 Hz (mud), +2.5 dB @3.8 kHz (presence), +2 dB air shelf,
#     de-esser, 3:1 compressor, limiter, then each take to -18 LUFS (final mix is -16 LUFS after music)
set -euo pipefail
in="$1"; out="$2"; mkdir -p "$out"
for f in "$in"/S*.wav; do
  ffmpeg -nostdin -y -loglevel error -i "$f" -af "\
silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.15,\
silenceremove=stop_periods=-1:stop_duration=0.75:stop_threshold=-42dB:stop_silence=0.45,\
areverse,silenceremove=start_periods=1:start_threshold=-42dB:start_silence=0.25,areverse,\
highpass=f=85:poles=2,afftdn=nr=10:nf=-50:tn=1,equalizer=f=220:t=q:w=1.2:g=-2.5,equalizer=f=3800:t=q:w=1.0:g=2.5,\
highshelf=f=10000:g=2,deesser=i=0.35:m=0.5:f=0.5,acompressor=threshold=-20dB:ratio=3:attack=8:release=120:makeup=2,\
alimiter=limit=0.89:attack=3:release=50,loudnorm=I=-18:TP=-2:LRA=7" -ar 48000 -ac 1 "$out/$(basename "$f")"
done
cp "$in"/*.json "$out"/ 2>/dev/null || true
echo "mastered $(ls "$out"/S*.wav | wc -l) takes -> $out"
