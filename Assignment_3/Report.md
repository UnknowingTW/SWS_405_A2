# SWS405 Digital Forensics - Assignment 3
## Demo Lab: How to Analyse Audio and Video Evidence

| | |
|---|---|
| **Student name** | Tandin Wangchuk |
| **Student number** | 02230304 |
| **Module tutor** | Pema Thinley |
| **Programme** | Software Engineering, College of Science and Technology, RUB |
| **Semester** | Autumn 2026 |
| **Date of examination** | 8 December 2026 |

---

## 1. Case and questions

A staff member recorded a voice memo and a phone video at Research Lab 2 on 3 September 2026. Later, two other files were shared: a WAV file that was said to be the "original, unedited" memo, and a shorter copy of the video. All the files are made up for this exercise and the case is not real.

| Exhibit | Role | Size (bytes) |
|---|---|---|
| `audio_original.m4a` | Known original voice memo (staff iPhone) | 339,551 |
| `audio_questioned.wav` | Questioned audio, labelled "Original recording - unedited" | 619,632 |
| `video_original.mov` | Known original phone video | 10,480,469 |
| `video_edited.mp4` | Questioned copy shared in a group chat | 557,691 |

**Questions I had to answer**

1. Is `audio_questioned.wav` an unedited copy of `audio_original.m4a`?
2. Is `video_edited.mp4` a true copy of `video_original.mov`?

## 2. Tools and method

The step numbers in this report match the screenshots and the files in `evidence/` (Steps 1-22). I followed the order of the lab guide, but I gave the mains hum test its own step (13). Because of this, from Step 13 onwards my step numbers are one higher than the guide's.

Tools and versions (Figure 1): FFmpeg / FFprobe 9.0.2, ExifTool 12.57, SoX 14.7.1, MediaInfo 26.10, sha256sum and file, on Kali Linux (kernel 7.2.15). I also wrote one small Python script, `tools/compare_audio.py`, which compares the two audio files using numbers.

How I worked:

- I unpacked the evidence into `demo/Evidence` and never changed it. I did all my analysis on copies in `demo/Working`, and saved results in `demo/Audio`, `demo/Frames` and `demo/Reports`.
- I ran every command through `tools/evidence.py`. It runs the exact command shown, saves the full output (with start time, how long it took and whether it succeeded) to `evidence/NN.txt`, and makes a labelled picture of that output in `screenshots/NN.png` (Figure NN). Important lines are highlighted.
- Where the lab guide says to look at a picture or listen, I also took a measurement, so that every finding is backed by a number. I measured the sound above 16.5 kHz, the 50 Hz hum, how closely the waveforms match, how much the picture changes between frames, and the loudness of the card-reader beep.

---

## 3. Part 1 - Preserving the evidence

### Step 1-2: Tools and workspace
![Figure 1](screenshots/01.png)
![Figure 2](screenshots/02.png)

### Step 3: Intake hash check
![Figure 3](screenshots/03.png)

All four files match the SHA-256 values in `SHA256SUMS.txt`. This means they are exactly the same files that were handed over. A hash is like a fingerprint of a file: if even one bit changes, the hash changes completely. But a matching hash only proves the file has not changed since it was handed over. It does not prove that what is inside the file is genuine.

| Exhibit | SHA-256 |
|---|---|
| audio_original.m4a | `c5cbb2da56248b40cb5d9d53ed1eee07ff94dfb4854d148ad16cd24552bd2ce7` |
| audio_questioned.wav | `b92450ae1a9966d7cf30f933807d1c23ea73f099d8b9af589a5270694956de15` |
| video_edited.mp4 | `1c8d234b70bffeb9582df6a40d7db5d990df8ba5fb92b5907c0a12dbca2841e4` |
| video_original.mov | `33b9b42ba3e14bc1052b00b73b3bb5f8e4a2d72a631d3f2f7fc29b18d8ad00b2` |

### Step 4: Working copies
![Figure 4](screenshots/04.png)

Each working copy has the same hash as its evidence file, so the copies are exactly the same. From this point I only worked on the files in `Working/`.

### Step 5: Real file type
![Figure 5](screenshots/05.png)

`file` looks at the first bytes inside a file to find out what it really is, instead of trusting the file extension. All four extensions are correct. There is already a first clue: the original video is an Apple QuickTime MOV file, but the questioned copy is an ordinary MP4 file.

---

## 4. Part 2 - Audio analysis

### Step 6: First check (where the speech and pauses are)
![Figure 6](screenshots/06.png)

`silencedetect` lists where the quiet pauses are in each file. The first three pauses are at the same times in both files (the difference is less than 0.2 ms): they end at 0.816 s and 2.213 s, and the third one starts at 4.183 s. In the original, the third pause continues until 4.604 s. In the questioned file it is cut off early at **4.441 s**. After that, the questioned file is never quiet enough to count as a pause again, because its background noise is louder. So the two files stop matching at about 4.44 s.

Listening notes: the words below are taken from the lab guide. I compared the two files by measurement (Step 14), and the words should be checked by listening with headphones using `ffplay`.

- Original (16.6 s): "Good afternoon. The examination paper is ready, for the printing committee. I will check it again tomorrow morning. Please do not send it to anyone tonight. It must stay locked in the office."
- Questioned (7.0 s): "Good afternoon. The examination paper is ready ... send it tonight." The background becomes noisier after "ready".

### Step 7: Stream properties (ffprobe)
![Figure 7](screenshots/07.png)

| Field | audio_original.m4a | audio_questioned.wav |
|---|---|---|
| Container | MOV/MP4 (M4A) | WAV |
| Codec | aac (lossy) | pcm_s16le (uncompressed) |
| Sample rate | 48,000 Hz | 44,100 Hz |
| Channels | 1 | 1 |
| Duration | 16.617 s | 7.024 s |
| Bit rate | 163 kb/s | 706 kb/s |

An iPhone voice memo is recorded as AAC at 48 kHz. A real copy of it would have the same sample rate and the same length. The questioned file has a different sample rate and is less than half as long, so it has been changed (converted and shortened). Its higher bit rate does not mean better quality. WAV is not compressed, so it is just a bigger file.

### Step 8: Hidden information in the files (ExifTool)
![Figure 8](screenshots/08.png)

- **Original:** `Create Date 2026:09:03 10:22:11` (this is UTC time, which is 16:22:11 in Bhutan), `Handler Description: Core Media Audio` (Apple's recording software), and `Comment: Recorded on iPhone 15 (Voice Memos)`.
- **Questioned:** `Software: Lavf60.16.100`, `Comment: Original recording - unedited`, `Date Created: 2026:09:03`.

`Lavf` is part of FFmpeg, which is a program for converting files, not something that records sound. The comment "unedited" is just text, and anyone can type it, so I treated it as a claim to check, not as proof. Also, this kind of information (metadata) can be changed, so this step gives clues, not proof.

### Step 9: WAV working copies
![Figure 9](screenshots/09.png)

I converted the original into a 44.1 kHz WAV file so both files could be compared sample by sample in SoX and in my script. The questioned file was already a WAV, so I just copied it instead of converting it again. Converting a file only changes its format. It cannot bring back sound that was lost when the file was compressed.

### Step 10-11: Spectrograms and the 16 kHz limit
![Figure 10](screenshots/10.png)

![Spectrogram of audio_original](demo/Reports/spec_original.png)

![Spectrogram of audio_questioned](demo/Reports/spec_questioned.png)

![Figure 11](screenshots/11.png)

A spectrogram is a picture of sound. Time goes from left to right, pitch (frequency) goes from bottom to top, and loudness is shown by colour.

- **The join at 4.44 s:** in the questioned file, the background suddenly becomes brighter (louder) at all frequencies at about 4.44 s, in a straight vertical line. Background noise in a real room does not change instantly like that. A join between two different recordings does. In the original, the background stays the same for all 16.6 s.
- **The 16 kHz limit:** the original has sound up to about 22 kHz. The questioned file has nothing above 16 kHz, as if it was cut off with a ruler. Figure 11 measures this: above 16.5 kHz the original's level is 0.000405 (-67.9 dBFS), while the questioned file's is 0.000004 (-108 dBFS), which is almost nothing. MP3 encoders cut off high sounds like this. So the "original WAV" was made from an MP3 file. This is the MP3-to-WAV warning from the slides: saving an MP3 as a WAV does not turn it back into a full-quality recording.

### Step 12: Background noise before and after the join
![Figure 12](screenshots/12.png)

| Pause measured | Original RMS | Questioned RMS |
|---|---|---|
| 0.1-0.7 s (before the join) | 0.0036 (-48.9 dBFS) | 0.0034 (-49.3 dBFS) |
| 6.2-6.9 s (after the join) | 0.0037 (-48.6 dBFS) | 0.0111 (-39.1 dBFS) |

I measured the background noise in quiet pauses, using dBFS = 20 x log10(RMS). In the original the background stays at about -49 dBFS the whole time. In the questioned file it gets about **10 dB louder** after the join. This means the second part was recorded in a noisier place. This is the background noise test.

### Step 13: Electrical hum (ENF)
![Figure 13](screenshots/13.png)

![Hum 0-500 Hz, questioned](demo/Reports/hum_questioned.png)

![Hum 0-500 Hz, original](demo/Reports/hum_original.png)

Electricity in Bhutan runs at 50 Hz, so recordings made indoors pick up a quiet humming sound at 50 Hz, and also at 100 and 150 Hz. In the questioned file the 50 Hz line is faint until about 4.4 s and then becomes much brighter. I measured the hum between 45 and 55 Hz (Figure 13):

| Window | Original | Questioned |
|---|---|---|
| 0.1-0.7 s | 0.000137 (-77.3 dBFS) | 0.000132 (-77.6 dBFS) |
| 6.2-6.9 s | 0.000142 (-77.0 dBFS) | 0.000382 (-68.4 dBFS) |

The hum in the original stays the same. In the questioned file it gets about 9 dB louder after the join. If the file were one continuous recording, the hum would stay the same all the way through. So the second part was recorded near different electrical equipment.

### Step 14: Comparing what is said
![Figure 14](screenshots/14.png)

![Waveform, original](demo/Reports/wave_original.png)
![Waveform, questioned](demo/Reports/wave_questioned.png)

Instead of only comparing the two files by eye in Audacity, I used my script `tools/compare_audio.py` to measure how closely the sound waves match. A score (correlation) of 1.000 means the sound is exactly the same.

1. The first 4.39 s of the questioned file match the start of the original with a score of **1.000**. So the first part is the original memo, with the same voice and the same pauses.
2. After the join, no half-second piece of the questioned file scores higher than **0.26-0.54** against any part of the original. So that sound does not exist in the original, and "send it tonight" was not copied from it. The closest phrase in the original is "Please do not send it to anyone tonight", and the words "for the printing committee" are missing from the questioned file.
3. The background levels (part [3] of the output) are the same in both files up to 4.19 s. From 4.44 to 4.69 s the questioned file is at -39.9 and -32.8 dBFS, while the original is at -51.5 and -46.0 dBFS. The noise jumps up suddenly, with no breath or natural pause in between.

### Step 15: Cleaning up a copy
![Figure 15](screenshots/15.png)

![Hum after notch filtering](demo/Reports/hum_enhanced.png)

I made a copy, `Audio/questioned_enhanced.wav`, and removed the hum from it with filters at 50, 100 and 150 Hz (each used twice to remove more). The hum after the join went down from 0.000382 (-68.4 dBFS) to 0.000211 (-73.5 dBFS), and the hum lines are much fainter in the picture, while the speech is not affected. The hashes in Figure 15 show that the working file is still the same as the evidence (`b92450ae...`), and the cleaned copy has a different hash (`24df71fb...`). The cleaned copy only makes listening easier. It is never used as evidence, and the exact command is saved in the log.

---

## 5. Part 3 - Video analysis

### Step 16: Format and stream details
![Figure 16](screenshots/16.png)

Viewing note: the guide says to step through both videos frame by frame in VLC. I did the same thing by extracting frames as pictures in Step 20 (Figure 20).

### Step 17: Phone, GPS and dates
![Figure 17](screenshots/17.png)

| Field | video_original.mov | video_edited.mp4 |
|---|---|---|
| Container | QuickTime MOV | MP4 (isom) |
| Video / audio codec | H.264 / AAC | H.264 / AAC |
| Resolution, frame rate | 1280 x 720, 30 fps | 1280 x 720, 30 fps |
| Duration | 20.000 s | 16.000 s |
| Video frames (nb_frames) | 600 | 480 |
| Bit rate | 4,192 kb/s | 279 kb/s |
| creation_time (UTC) | 2026-09-03 10:22:11 | 2026-09-05 02:41:07 |
| Make, model, software | Apple, iPhone 15, iOS 17.6 | none |
| GPS | 27 deg 28' 22.08" N, 89 deg 38' 20.40" E (Thimphu) | none |
| Encoder / compressor | H.264 (Apple) | Lavf60.16.100 / Lavc60.31.102 libx264 |

- **Time:** the original was created at 16:22:11 Bhutan time, which matches the REC clock shown on its first frame. The edited copy was created two days later, on 5 September.
- **Frames:** 600 - 480 = **120 frames are missing**. At 30 frames per second that is 4.0 seconds. The size and frame rate are the same.
- **Processing:** Lavf/libx264 means FFmpeg was used, which is used for editing and converting videos. The phone make, model and GPS location have been removed. This often happens when a video is converted or uploaded to social media. Missing information alone does not prove anything, but here it agrees with the other evidence.

### Step 18: Frame types (I, P and B frames)
![Figure 18](screenshots/18.png)

An I-frame is a complete picture. P-frames and B-frames only store what changed since other frames. A phone camera puts a complete I-frame at regular intervals.

- **Original:** 20 I-frames, one every second (0, 1, 2 ... 19 s), plus 200 P-frames and 380 B-frames. This regular pattern is what a phone camera produces.
- **Edited:** only 2 I-frames (at 0 s and 8.33 s), plus 128 P-frames and 350 B-frames.

The pattern has completely changed, so the video was re-encoded (rebuilt), not just copied. This tells us the video was processed, but not where it was cut.

### Step 19: Frame fingerprints (framemd5)
![Figure 19](screenshots/19.png)

I made a hash (fingerprint) of every frame in both videos: 600 frames in the original and 480 in the edited copy. **0** frames in the edited video match any frame in the original. This means every single frame was compressed again, which agrees with Step 18. If someone had just cut the video without re-encoding it (`-c copy`), many frames would still match.

### Step 20: Finding the cut
![Figure 20](screenshots/20.png)

I measured how much the picture changes from one frame to the next. Because the camera does not move, the changes are normally tiny. The biggest change in the edited video is at **9.000 s** (score 0.031, about four times bigger than the next one). That is between the 270th and 271st frames. Here are those two frames side by side:

![Frames 270 and 271 of video_edited.mp4](demo/Reports/cut_frames.png)

The frame counter on the screen jumps from **FRAME 0270 to FRAME 0391**, and the REC clock jumps from **16:22:19 to 16:22:24**. On the left, a person is standing at the door. On the right, the door is already open and no one is there. These are the frames that are missing from the edited copy, taken from the original (every 24th frame from 271 to 391):

![Original frames 271-391](demo/Reports/removed_frames_original.png)

In the original, frames 271-390 show the person at the card reader (the reader light turns green at frame 319), the door opening, and the person walking into Research Lab 2. This is the part that was removed.

### Step 21: Sounds in the videos
![Figure 21](screenshots/21.png)

![Soundtrack spectrogram, original](demo/Reports/events_original.png)

![Soundtrack spectrogram, edited](demo/Reports/events_edited.png)

In the original video's sound, I can see speech from 0.4 to 5 s, footsteps as thin vertical lines every half second, two card-reader beeps as short lines at about 1.8 kHz around 10.2 s and 10.45 s, the door at about 10.6 s, more footsteps, and the door closing at 14.0 s. I measured the loudness between 1.7 and 1.9 kHz, where the beeps are (Figure 21). In the original it rises to between -29 and -24 dBFS from 10.0 to 10.75 s. In the edited video nothing in that range is louder than -45 dBFS, except at 0.5 s, which is speech that both files share. **The beeps are gone.** In the edited video, the door closing is heard at about 10.0 s instead of 14.0 s (4 seconds earlier). So the sound shows the same 4-second cut, and it shows what was removed.

---

## 6. Part 4 - Closing the case

### Step 22: Final hash check
![Figure 22](screenshots/22.png)

At the end of the examination (2026-12-08 01:27:27), all four evidence files still had the same SHA-256 hashes as at the start. This shows my analysis did not change the evidence.

### Step 23: Summary of findings

**VIDEO AND AUDIO EXAMINATION - SUMMARY OF FINDINGS**

Examiner: Tandin Wangchuk (02230304)   Date: 8 December 2026
Tools: sha256sum, file, ExifTool 12.57, FFprobe/FFmpeg 9.0.2, SoX 14.7.1, MediaInfo, Python 3

1. **The evidence was not changed.** All four files had the same SHA-256 hashes at the start (01:22:21) and the end (01:27:27) of the examination. All the work was done on copies.

2. **audio_questioned.wav compared with audio_original.m4a**
   a. The file says it was made with Lavf60.16.100 (FFmpeg), which is conversion software, not a recorder. It is a 44.1 kHz WAV, while the original is a 48 kHz AAC file.
   b. It has no sound above 16 kHz (-108 dBFS above 16.5 kHz, compared with -67.9 dBFS in the original). This is consistent with the file having been an MP3 before. So it is not an original full-quality recording, even though its comment says "Original recording - unedited".
   c. At 4.44 s the background noise rises from about -49 dBFS to -39 dBFS, and the 50 Hz electrical hum gets about 9 dB louder. Both are consistent with two recordings made in different places being joined together.
   d. The first 4.39 s are exactly the same as the start of audio_original.m4a (score 1.000). The sound after 4.44 s does not match any part of the original (best score 0.54). The phrase "send it tonight" was not found in audio_original.m4a.
   **Finding:** signs of editing were found at 4.44 s.

3. **video_edited.mp4 compared with video_original.mov**
   a. It has 480 frames instead of 600 (16.0 s instead of 20.0 s), with the same picture size and frame rate.
   b. It was created on 2026-09-05 with Lavf / libx264 (FFmpeg). The phone and GPS information has been removed.
   c. It has 2 I-frames instead of 20, and none of its 480 frames match the original exactly, so the whole video was re-encoded.
   d. Between frames 270 and 271 the frame counter on the screen jumps from 0270 to 0391 and the clock from 16:22:19 to 16:22:24. In the original, frames 271-390 show a person using the card reader and going into Research Lab 2.
   e. The card-reader beeps (at about 10.2 s and 10.45 s) and the footsteps heard in the original are missing from the edited video's sound.
   **Finding:** 120 frames (4.0 s) were removed and the video was re-encoded.

4. **Limitations.** Metadata can be changed. The spoken words are taken from the lab guide and should be checked by listening; I compared the sound by measuring how the waveforms match. Who made these edits, and why, is not part of this technical examination.

I used careful words such as "signs of editing" and "consistent with", not "proved fake". A forensic report should only say what the evidence shows. If I had found nothing, the correct thing to write would be "no evidence of editing was found", not "proved genuine".

---

## 7. Files in this submission

- `Report.md` - this report
- `Investigation_Log.md` - every command in the order it was run, with times and exit codes
- `screenshots/NN.png` - labelled screenshots (Figures 1-22)
- `evidence/NN.txt` - full output of each step; `evidence/log.json`
- `demo/Evidence/` - the original evidence files (not changed). The working copies in `demo/Working/` are not included because they are identical to `demo/Evidence/` (same SHA-256, see Step 4)
- `demo/Reports/` - spectrograms, frame pictures, ffprobe/ExifTool reports, frame lists and frame hashes
- `demo/Audio/`, `demo/Frames/` - WAV working files, the cleaned copy, extracted frames
- `tools/` - `evidence.py` (runs the steps), `steps.py` (the commands), `compare_audio.py` (compares the audio)
