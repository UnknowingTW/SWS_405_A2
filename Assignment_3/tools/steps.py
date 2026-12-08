# Step definitions for the SWS405 audio/video demo lab: (id, title, command, highlight-regex)
# Every command runs in Assignment_3/demo/ (Evidence, Working, Audio, Frames, Reports).

FP = ('ffprobe -v error -show_entries format=format_name,duration,bit_rate:'
      'stream=codec_name,sample_rate,channels -of default=noprint_wrappers=1')
FPV = ('ffprobe -v error -show_entries format=format_name,duration,bit_rate:format_tags=creation_time,encoder:'
       'stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames -of default=noprint_wrappers=1')
RMS = 'stat 2>&1 | grep "RMS     amp"'
NOTCH = ','.join(['bandreject=f=%d:width_type=h:w=6' % f for f in (50, 100, 150)] * 2)

STEPS = [
 # ---------------- Part 1 - Preserve
 ('01', 'Record tool versions',
  'ffmpeg -version | head -1; ffprobe -version | head -1; echo "exiftool $(exiftool -ver)"; sox --version; mediainfo --version | tail -1; uname -sr',
  r'version|exiftool|SoX|MediaInfo'),
 ('02', 'Workspace created and evidence unpacked',
  'ls -l Evidence; echo; ls -d */', r'audio_|video_'),
 ('03', 'Verify intake SHA-256 hashes',
  'cd Evidence && sha256sum -c SHA256SUMS.txt && date "+checked at %Y-%m-%d %H:%M:%S"', r': OK'),
 ('04', 'Make working copies and confirm they match',
  'cp Evidence/audio_* Evidence/video_* Working/ && sha256sum Evidence/audio_* Evidence/video_* Working/*', r'c5cbb2da'),
 ('05', 'Identify the real file type',
  'file Working/*', r'QuickTime|MP4 Base|PCM|M4A'),
 # ---------------- Part 2 - Audio
 ('06', 'First-pass screen: speech/silence timeline of both recordings',
  'for f in Working/audio_original.m4a Working/audio_questioned.wav; do echo "== $f"; '
  'ffmpeg -hide_banner -nostats -i $f -af silencedetect=noise=-35dB:d=0.25 -f null - 2>&1 | grep -oE "silence_(start|end): [0-9.]+" | paste -sd" " | fold -w 140; done',
  r'=='),
 ('07', 'Stream properties with ffprobe',
  f'for f in Working/audio_original.m4a Working/audio_questioned.wav; do echo "== $f"; {FP} $f; done',
  r'sample_rate|duration|codec_name'),
 ('08', 'Embedded metadata with ExifTool',
  'exiftool -a -G1 Working/audio_original.m4a Working/audio_questioned.wav | grep -iE "^=+|Create|Handler|Comment|Software|Encoder|Date|Duration|Sample Rate|Audio Format|Encoding"',
  r'Lavf|Comment|Core Media|Handler Description|Software'),
 ('09', 'Make WAV working copies for analysis',
  'ffmpeg -hide_banner -loglevel error -y -i Working/audio_original.m4a -ar 44100 Audio/original_work.wav && '
  'cp Working/audio_questioned.wav Audio/questioned_work.wav && ls -l Audio/', r'_work\.wav'),
 ('10', 'Full-band spectrograms of both recordings',
  'sox Audio/original_work.wav -n spectrogram -x 1000 -z 90 -t "audio_original" -o Reports/spec_original.png && '
  'sox Audio/questioned_work.wav -n spectrogram -x 1000 -z 90 -t "audio_questioned" -o Reports/spec_questioned.png && '
  'ls -l Reports/spec_*.png', r'spec_'),
 ('11', 'Frequency ceiling: energy above 16.5 kHz (MP3 cut-off test)',
  'for f in original questioned; do printf "%-11s " $f; sox Audio/${f}_work.wav -n sinc 16500 ' + RMS + '; done',
  r'RMS'),
 ('12', 'Noise floor in pauses before and after the join',
  'for f in original questioned; do for w in "0.1 0.6" "6.2 0.7"; do set -- $w; '
  'r=$(sox Audio/${f}_work.wav -n trim $1 $2 stat 2>&1 | awk \'/RMS     amp/{print $3}\'); '
  'python3 -c "import math,sys;f,s,d,r=sys.argv[1:];s,d,r=float(s),float(d),float(r);print(f\'{f:<11} pause {s:3.1f}-{s+d:3.1f} s   RMS {r:.4f}   = {20*math.log10(r):6.1f} dBFS\')" $f $1 $2 $r; done; done',
  r'questioned'),
 ('13', 'Mains hum (ENF): 0-500 Hz spectrogram and 50 Hz level',
  'sox Audio/questioned_work.wav -n remix 1 sinc 20-400 gain -n rate 1k spectrogram -X 100 -y 257 -z 85 -t "questioned 0-500 Hz" -o Reports/hum_questioned.png && '
  'sox Audio/original_work.wav -n remix 1 sinc 20-400 gain -n rate 1k spectrogram -X 100 -y 257 -z 85 -t "original 0-500 Hz" -o Reports/hum_original.png && '
  'for f in original questioned; do for w in "0.1 0.6" "6.2 0.7"; do set -- $w; printf "%-11s 45-55 Hz band, %3s s +%s s: " $f $1 $2; '
  'sox Audio/${f}_work.wav -n trim $1 $2 sinc 45-55 ' + RMS + '; done; done',
  r'questioned'),
 ('14', 'Content comparison: cross-correlate questioned vs original',
  'python3 ../tools/compare_audio.py Audio/original_work.wav Audio/questioned_work.wav 4.44 && '
  'ffmpeg -hide_banner -loglevel error -y -i Audio/original_work.wav -filter_complex "showwavespic=s=1600x240:colors=#3060c0" -frames:v 1 Reports/wave_original.png && '
  'ffmpeg -hide_banner -loglevel error -y -i Audio/questioned_work.wav -filter_complex "showwavespic=s=1600x240:colors=#c04030" -frames:v 1 Reports/wave_questioned.png',
  r'correlation|questioned  '),
 ('15', 'Enhancement on a copy: notch out 50/100/150 Hz hum',
  f'ffmpeg -hide_banner -loglevel error -y -i Audio/questioned_work.wav -af "{NOTCH}" Audio/questioned_enhanced.wav && '
  'sox Audio/questioned_enhanced.wav -n remix 1 sinc 20-400 gain -n rate 1k spectrogram -X 100 -y 257 -z 85 -t "enhanced 0-500 Hz" -o Reports/hum_enhanced.png && '
  'printf "50 Hz band after join, before: "; sox Audio/questioned_work.wav -n trim 6.2 0.7 sinc 45-55 ' + RMS + '; '
  'printf "50 Hz band after join, after:  "; sox Audio/questioned_enhanced.wav -n trim 6.2 0.7 sinc 45-55 ' + RMS + '; '
  'sha256sum Working/audio_questioned.wav Audio/questioned_work.wav Audio/questioned_enhanced.wav',
  r'RMS|enhanced'),
 # ---------------- Part 3 - Video
 ('16', 'Container, codec and stream properties (ffprobe)',
  f'for f in Working/video_original.mov Working/video_edited.mp4; do echo "== $f"; {FPV} $f; done; '
  'ffprobe -hide_banner -show_format -show_streams Working/video_original.mov > Reports/ffprobe_original.txt 2>&1; '
  'ffprobe -hide_banner -show_format -show_streams Working/video_edited.mp4 > Reports/ffprobe_edited.txt 2>&1',
  r'nb_frames|duration|creation_time|encoder|bit_rate'),
 ('17', 'Device, GPS and dates with ExifTool',
  'exiftool -ee -G3 Working/video_original.mov > Reports/exif_original.txt; exiftool -ee -G3 Working/video_edited.mp4 > Reports/exif_edited.txt; '
  'exiftool -Make -Model -Software -GPSPosition -CreationDate -CreateDate -CompressorName -Encoder Working/video_original.mov Working/video_edited.mp4',
  r'Make|Model|GPS|Creat|Encoder|Compressor'),
 ('18', 'Frame types and GOP structure',
  'ffprobe -v error -select_streams v:0 -show_entries frame=best_effort_timestamp_time,pict_type -of csv=p=0 Working/video_original.mov > Reports/frames_original.csv; '
  'ffprobe -v error -select_streams v:0 -show_entries frame=best_effort_timestamp_time,pict_type -of csv=p=0 Working/video_edited.mp4 > Reports/frames_edited.csv; '
  'for f in original edited; do echo "== $f: $(wc -l < Reports/frames_$f.csv) frames, $(grep -c I Reports/frames_$f.csv) I-frames"; '
  'echo "   I-frame positions (s): $(grep I Reports/frames_$f.csv | cut -d, -f1 | paste -sd" ")"; '
  'echo "   frame types: $(cut -d, -f2 Reports/frames_$f.csv | sort | uniq -c | paste -sd" ")"; done',
  r'=='),
 ('19', 'Frame hashes (framemd5): identical frames?',
  'ffmpeg -hide_banner -loglevel error -y -i Working/video_original.mov -map 0:v -f framemd5 Reports/original.md5 && '
  'ffmpeg -hide_banner -loglevel error -y -i Working/video_edited.mp4 -map 0:v -f framemd5 Reports/edited.md5 && '
  "awk -F, '!/^#/{print $NF}' Reports/original.md5 | sort > Reports/h1.txt && "
  "awk -F, '!/^#/{print $NF}' Reports/edited.md5 | sort > Reports/h2.txt && "
  'echo "frames hashed: original $(wc -l < Reports/h1.txt), edited $(wc -l < Reports/h2.txt)"; '
  'echo "identical frame hashes: $(comm -12 Reports/h1.txt Reports/h2.txt | wc -l)"',
  r'identical'),
 ('20', 'Extract frames and locate the cut',
  'rm -f Frames/edited_*.png; ffmpeg -hide_banner -loglevel error -i Working/video_edited.mp4 -vf fps=1 Frames/edited_%04d.png && ls Frames | wc -l && '
  'ffmpeg -hide_banner -loglevel error -y -i Working/video_edited.mp4 -vf "select=\'between(n,269,270)\',scale=640:-1,tile=2x1" -frames:v 1 Reports/cut_frames.png && '
  'ffmpeg -hide_banner -loglevel error -y -i Working/video_original.mov -vf "select=\'between(n,269,390)*not(mod(n-270,24))\',scale=320:-1,tile=3x2" -frames:v 1 Reports/removed_frames_original.png && '
  'echo "largest frame-to-frame scene-change scores in video_edited.mp4:"; '
  'ffmpeg -hide_banner -i Working/video_edited.mp4 -vf "select=\'gte(scene,0)\',metadata=print:key=lavfi.scene_score" -f null - 2>&1 | '
  'grep -oE "pts_time:[0-9.]+|scene_score=[0-9.]+" | paste - - | sort -t= -k2 -rn | head -3; '
  'ls -l Reports/cut_frames.png Reports/removed_frames_original.png',
  r'pts_time|cut_frames|removed'),
 ('21', 'Extract soundtracks and analyse sound events',
  'ffmpeg -hide_banner -loglevel error -y -i Working/video_original.mov -vn -acodec pcm_s16le Audio/video_original_audio.wav && '
  'ffmpeg -hide_banner -loglevel error -y -i Working/video_edited.mp4 -vn -acodec pcm_s16le Audio/video_edited_audio.wav && '
  'sox Audio/video_original_audio.wav -n spectrogram -x 1000 -z 80 -t "video_original soundtrack" -o Reports/events_original.png && '
  'sox Audio/video_edited_audio.wav -n spectrogram -x 800 -z 80 -t "video_edited soundtrack" -o Reports/events_edited.png && '
  'for f in original edited; do echo "== $f: card-reader beep band (1.7-1.9 kHz), 0.25 s windows above -45 dBFS:"; '
  'for t in $(seq 0 0.25 19.75); do r=$(sox Audio/video_${f}_audio.wav -n trim $t 0.25 sinc 1700-1900 stat 2>&1 | awk \'/RMS     amp/{print $3}\'); '
  '[ -n "$r" ] && python3 -c "import math,sys;r=float(sys.argv[1]);t=sys.argv[2];print(f\'   {t:>5} s  {20*math.log10(max(r,1e-9)):6.1f} dBFS\') if r>0.0056 else None" $r $t; done; done',
  r'dBFS'),
 # ---------------- Part 4 - Close
 ('22', 'Verify the evidence hashes again (end of examination)',
  'cd Evidence && sha256sum -c SHA256SUMS.txt && date "+checked at %Y-%m-%d %H:%M:%S"', r': OK|checked'),
]
