# Assignment 3 - Audio and Video Evidence Analysis

**SWS405 Digital Forensics** | Tandin Wangchuk (02230304) | Tutor: Pema Thinley | Autumn 2026

Forensic examination of a questioned voice memo and a questioned video, compared with the known originals, following the SWS405 demo lab (Steps 1-23).

## Start here

- **[Report.md](Report.md)** - the full report: every step with its screenshot, measurements, spectrograms, frame pictures and the summary of findings
- **[Investigation_Log.md](Investigation_Log.md)** - every command in the order it was run, with times and exit codes
- `SWS405 Demo Lab ... .docx` and `Audio-guide(1).docx` - the lab instructions provided
- `SWS405_Demo_Audio_Video(1).zip` - the evidence pack provided

## Findings in short

- **Integrity:** all four exhibits matched their SHA-256 hashes at the start and end of the examination.
- **audio_questioned.wav:** signs of editing were found at 4.44 s. It was made with FFmpeg, it was decoded from an MP3 (nothing above 16 kHz), and at 4.44 s the background noise rises by about 10 dB and the 50 Hz hum by about 9 dB. The first 4.39 s match the original exactly; the part after the join does not appear in the original.
- **video_edited.mp4:** 120 frames (4.0 s) were removed and the video was re-encoded. The frame counter jumps from 0270 to 0391, and the removed part shows a person using the card reader and entering Research Lab 2. The card-reader beeps are missing from the soundtrack, and the phone and GPS metadata were stripped.

## Folder contents

| Path | What it holds |
|---|---|
| `Report.md` | Main report |
| `Investigation_Log.md` | Command log |
| `screenshots/NN.png` | Labelled screenshot of each step (Figures 1-22) |
| `evidence/NN.txt` | Full output of each step, with start time, duration and exit code |
| `demo/Evidence/` | The evidence files, never changed |
| `demo/Working/` | Working copies used for analysis (not in the repository: identical to `demo/Evidence/`, recreate with `cp demo/Evidence/audio_* demo/Evidence/video_* demo/Working/`) |
| `demo/Audio/` | WAV working files, soundtracks taken from the videos, the hum-filtered copy |
| `demo/Frames/` | One frame per second taken from the edited video |
| `demo/Reports/` | Spectrograms, waveform pictures, cut frames, ffprobe and ExifTool reports, frame lists and frame hashes |
| `tools/` | `evidence.py` (runs steps, saves output, makes screenshots), `steps.py` (the commands), `compare_audio.py` (compares the two audio files) |

## Tools used

Kali Linux, FFmpeg / FFprobe 9.0.2, ExifTool 12.57, SoX 14.7.1, MediaInfo 26.10, sha256sum, file, Python 3 (NumPy, Pillow).

## How to re-run

```bash
cd Assignment_3
mkdir -p demo/{Evidence,Working,Audio,Frames,Reports}
unzip -o 'SWS405_Demo_Audio_Video(1).zip' -d demo/Evidence
python3 tools/evidence.py             # run all 22 steps
python3 tools/evidence.py 12,20       # re-run selected steps
python3 tools/evidence.py --render    # redraw screenshots from saved output
```

Note: the spoken words in Step 6 are taken from the lab guide and should be checked by listening (`ffplay -autoexit -nodisp demo/Working/audio_questioned.wav`).
