# SWS405 Assignment 3 - Investigation Log (Audio and Video Evidence)

Examiner: Tandin Wangchuk (02230304)

Every command below was run in `demo/` (Evidence, Working, Audio, Frames, Reports). The complete output of each step is in `evidence/<step>.txt` and the screenshot in `screenshots/<step>.png`. Steps 12 and 20 were run a second time after fixing the command (first attempt: `bc` not installed; scene threshold too high), so their times are later than Step 21; Step 22 was then repeated so the final hash check is the last action.

**Step 1 - Record tool versions**  (2026-12-08 01:22:20, 0.6s, exit 0)

```bash
ffmpeg -version | head -1; ffprobe -version | head -1; echo "exiftool $(exiftool -ver)"; sox --version; mediainfo --version | tail -1; uname -sr
```

**Step 2 - Workspace created and evidence unpacked**  (2026-12-08 01:22:21, 0.0s, exit 0)

```bash
ls -l Evidence; echo; ls -d */
```

**Step 3 - Verify intake SHA-256 hashes**  (2026-12-08 01:22:21, 0.0s, exit 0)

```bash
cd Evidence && sha256sum -c SHA256SUMS.txt && date "+checked at %Y-%m-%d %H:%M:%S"
```

**Step 4 - Make working copies and confirm they match**  (2026-12-08 01:22:21, 0.0s, exit 0)

```bash
cp Evidence/audio_* Evidence/video_* Working/ && sha256sum Evidence/audio_* Evidence/video_* Working/*
```

**Step 5 - Identify the real file type**  (2026-12-08 01:22:21, 0.0s, exit 0)

```bash
file Working/*
```

**Step 6 - First-pass screen: speech/silence timeline of both recordings**  (2026-12-08 01:22:21, 0.2s, exit 0)

```bash
for f in Working/audio_original.m4a Working/audio_questioned.wav; do echo "== $f"; ffmpeg -hide_banner -nostats -i $f -af silencedetect=noise=-35dB:d=0.25 -f null - 2>&1 | grep -oE "silence_(start|end): [0-9.]+" | paste -sd" " | fold -w 140; done
```

**Step 7 - Stream properties with ffprobe**  (2026-12-08 01:22:21, 0.1s, exit 0)

```bash
for f in Working/audio_original.m4a Working/audio_questioned.wav; do echo "== $f"; ffprobe -v error -show_entries format=format_name,duration,bit_rate:stream=codec_name,sample_rate,channels -of default=noprint_wrappers=1 $f; done
```

**Step 8 - Embedded metadata with ExifTool**  (2026-12-08 01:22:21, 0.5s, exit 0)

```bash
exiftool -a -G1 Working/audio_original.m4a Working/audio_questioned.wav | grep -iE "^=+|Create|Handler|Comment|Software|Encoder|Date|Duration|Sample Rate|Audio Format|Encoding"
```

**Step 9 - Make WAV working copies for analysis**  (2026-12-08 01:22:22, 0.1s, exit 0)

```bash
ffmpeg -hide_banner -loglevel error -y -i Working/audio_original.m4a -ar 44100 Audio/original_work.wav && cp Working/audio_questioned.wav Audio/questioned_work.wav && ls -l Audio/
```

**Step 10 - Full-band spectrograms of both recordings**  (2026-12-08 01:22:22, 0.2s, exit 0)

```bash
sox Audio/original_work.wav -n spectrogram -x 1000 -z 90 -t "audio_original" -o Reports/spec_original.png && sox Audio/questioned_work.wav -n spectrogram -x 1000 -z 90 -t "audio_questioned" -o Reports/spec_questioned.png && ls -l Reports/spec_*.png
```

**Step 11 - Frequency ceiling: energy above 16.5 kHz (MP3 cut-off test)**  (2026-12-08 01:22:22, 0.0s, exit 0)

```bash
for f in original questioned; do printf "%-11s " $f; sox Audio/${f}_work.wav -n sinc 16500 stat 2>&1 | grep "RMS     amp"; done
```

**Step 12 - Noise floor in pauses before and after the join**  (2026-12-08 01:25:13, 0.1s, exit 0)

```bash
for f in original questioned; do for w in "0.1 0.6" "6.2 0.7"; do set -- $w; r=$(sox Audio/${f}_work.wav -n trim $1 $2 stat 2>&1 | awk '/RMS     amp/{print $3}'); python3 -c "import math,sys;f,s,d,r=sys.argv[1:];s,d,r=float(s),float(d),float(r);print(f'{f:<11} pause {s:3.1f}-{s+d:3.1f} s   RMS {r:.4f}   = {20*math.log10(r):6.1f} dBFS')" $f $1 $2 $r; done; done
```

**Step 13 - Mains hum (ENF): 0-500 Hz spectrogram and 50 Hz level**  (2026-12-08 01:22:22, 0.3s, exit 0)

```bash
sox Audio/questioned_work.wav -n remix 1 sinc 20-400 gain -n rate 1k spectrogram -X 100 -y 257 -z 85 -t "questioned 0-500 Hz" -o Reports/hum_questioned.png && sox Audio/original_work.wav -n remix 1 sinc 20-400 gain -n rate 1k spectrogram -X 100 -y 257 -z 85 -t "original 0-500 Hz" -o Reports/hum_original.png && for f in original questioned; do for w in "0.1 0.6" "6.2 0.7"; do set -- $w; printf "%-11s 45-55 Hz band, %3s s +%s s: " $f $1 $2; sox Audio/${f}_work.wav -n trim $1 $2 sinc 45-55 stat 2>&1 | grep "RMS     amp"; done; done
```

**Step 14 - Content comparison: cross-correlate questioned vs original**  (2026-12-08 01:22:23, 143.8s, exit 0)

```bash
python3 ../tools/compare_audio.py Audio/original_work.wav Audio/questioned_work.wav 4.44 && ffmpeg -hide_banner -loglevel error -y -i Audio/original_work.wav -filter_complex "showwavespic=s=1600x240:colors=#3060c0" -frames:v 1 Reports/wave_original.png && ffmpeg -hide_banner -loglevel error -y -i Audio/questioned_work.wav -filter_complex "showwavespic=s=1600x240:colors=#c04030" -frames:v 1 Reports/wave_questioned.png
```

**Step 15 - Enhancement on a copy: notch out 50/100/150 Hz hum**  (2026-12-08 01:24:47, 0.2s, exit 0)

```bash
ffmpeg -hide_banner -loglevel error -y -i Audio/questioned_work.wav -af "bandreject=f=50:width_type=h:w=6,bandreject=f=100:width_type=h:w=6,bandreject=f=150:width_type=h:w=6,bandreject=f=50:width_type=h:w=6,bandreject=f=100:width_type=h:w=6,bandreject=f=150:width_type=h:w=6" Audio/questioned_enhanced.wav && sox Audio/questioned_enhanced.wav -n remix 1 sinc 20-400 gain -n rate 1k spectrogram -X 100 -y 257 -z 85 -t "enhanced 0-500 Hz" -o Reports/hum_enhanced.png && printf "50 Hz band after join, before: "; sox Audio/questioned_work.wav -n trim 6.2 0.7 sinc 45-55 stat 2>&1 | grep "RMS     amp"; printf "50 Hz band after join, after:  "; sox Audio/questioned_enhanced.wav -n trim 6.2 0.7 sinc 45-55 stat 2>&1 | grep "RMS     amp"; sha256sum Working/audio_questioned.wav Audio/questioned_work.wav Audio/questioned_enhanced.wav
```

**Step 16 - Container, codec and stream properties (ffprobe)**  (2026-12-08 01:24:47, 0.3s, exit 0)

```bash
for f in Working/video_original.mov Working/video_edited.mp4; do echo "== $f"; ffprobe -v error -show_entries format=format_name,duration,bit_rate:format_tags=creation_time,encoder:stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames -of default=noprint_wrappers=1 $f; done; ffprobe -hide_banner -show_format -show_streams Working/video_original.mov > Reports/ffprobe_original.txt 2>&1; ffprobe -hide_banner -show_format -show_streams Working/video_edited.mp4 > Reports/ffprobe_edited.txt 2>&1
```

**Step 17 - Device, GPS and dates with ExifTool**  (2026-12-08 01:24:47, 1.6s, exit 0)

```bash
exiftool -ee -G3 Working/video_original.mov > Reports/exif_original.txt; exiftool -ee -G3 Working/video_edited.mp4 > Reports/exif_edited.txt; exiftool -Make -Model -Software -GPSPosition -CreationDate -CreateDate -CompressorName -Encoder Working/video_original.mov Working/video_edited.mp4
```

**Step 18 - Frame types and GOP structure**  (2026-12-08 01:24:49, 3.3s, exit 0)

```bash
ffprobe -v error -select_streams v:0 -show_entries frame=best_effort_timestamp_time,pict_type -of csv=p=0 Working/video_original.mov > Reports/frames_original.csv; ffprobe -v error -select_streams v:0 -show_entries frame=best_effort_timestamp_time,pict_type -of csv=p=0 Working/video_edited.mp4 > Reports/frames_edited.csv; for f in original edited; do echo "== $f: $(wc -l < Reports/frames_$f.csv) frames, $(grep -c I Reports/frames_$f.csv) I-frames"; echo "   I-frame positions (s): $(grep I Reports/frames_$f.csv | cut -d, -f1 | paste -sd" ")"; echo "   frame types: $(cut -d, -f2 Reports/frames_$f.csv | sort | uniq -c | paste -sd" ")"; done
```

**Step 19 - Frame hashes (framemd5): identical frames?**  (2026-12-08 01:24:52, 2.3s, exit 0)

```bash
ffmpeg -hide_banner -loglevel error -y -i Working/video_original.mov -map 0:v -f framemd5 Reports/original.md5 && ffmpeg -hide_banner -loglevel error -y -i Working/video_edited.mp4 -map 0:v -f framemd5 Reports/edited.md5 && awk -F, '!/^#/{print $NF}' Reports/original.md5 | sort > Reports/h1.txt && awk -F, '!/^#/{print $NF}' Reports/edited.md5 | sort > Reports/h2.txt && echo "frames hashed: original $(wc -l < Reports/h1.txt), edited $(wc -l < Reports/h2.txt)"; echo "identical frame hashes: $(comm -12 Reports/h1.txt Reports/h2.txt | wc -l)"
```

**Step 20 - Extract frames and locate the cut**  (2026-12-08 01:25:26, 1.4s, exit 0)

```bash
rm -f Frames/edited_*.png; ffmpeg -hide_banner -loglevel error -i Working/video_edited.mp4 -vf fps=1 Frames/edited_%04d.png && ls Frames | wc -l && ffmpeg -hide_banner -loglevel error -y -i Working/video_edited.mp4 -vf "select='between(n,269,270)',scale=640:-1,tile=2x1" -frames:v 1 Reports/cut_frames.png && ffmpeg -hide_banner -loglevel error -y -i Working/video_original.mov -vf "select='between(n,269,390)*not(mod(n-270,24))',scale=320:-1,tile=3x2" -frames:v 1 Reports/removed_frames_original.png && echo "largest frame-to-frame scene-change scores in video_edited.mp4:"; ffmpeg -hide_banner -i Working/video_edited.mp4 -vf "select='gte(scene,0)',metadata=print:key=lavfi.scene_score" -f null - 2>&1 | grep -oE "pts_time:[0-9.]+|scene_score=[0-9.]+" | paste - - | sort -t= -k2 -rn | head -3; ls -l Reports/cut_frames.png Reports/removed_frames_original.png
```

**Step 21 - Extract soundtracks and analyse sound events**  (2026-12-08 01:24:56, 3.6s, exit 0)

```bash
ffmpeg -hide_banner -loglevel error -y -i Working/video_original.mov -vn -acodec pcm_s16le Audio/video_original_audio.wav && ffmpeg -hide_banner -loglevel error -y -i Working/video_edited.mp4 -vn -acodec pcm_s16le Audio/video_edited_audio.wav && sox Audio/video_original_audio.wav -n spectrogram -x 1000 -z 80 -t "video_original soundtrack" -o Reports/events_original.png && sox Audio/video_edited_audio.wav -n spectrogram -x 800 -z 80 -t "video_edited soundtrack" -o Reports/events_edited.png && for f in original edited; do echo "== $f: card-reader beep band (1.7-1.9 kHz), 0.25 s windows above -45 dBFS:"; for t in $(seq 0 0.25 19.75); do r=$(sox Audio/video_${f}_audio.wav -n trim $t 0.25 sinc 1700-1900 stat 2>&1 | awk '/RMS     amp/{print $3}'); [ -n "$r" ] && python3 -c "import math,sys;r=float(sys.argv[1]);t=sys.argv[2];print(f'   {t:>5} s  {20*math.log10(max(r,1e-9)):6.1f} dBFS') if r>0.0056 else None" $r $t; done; done
```

**Step 22 - Verify the evidence hashes again (end of examination)**  (2026-12-08 01:27:27, 0.0s, exit 0)

```bash
cd Evidence && sha256sum -c SHA256SUMS.txt && date "+checked at %Y-%m-%d %H:%M:%S"
```
