# SWS405 Digital Forensics - Assignment 2
## MemLabs Memory Forensics (Labs 1-5)

| | |
|---|---|
| **Student name** | Tandin Wangchuk |
| **Student number** | 02230304 |
| **Module tutor** | Pema Thinley |
| **Programme** | Software Engineering, College of Science and Technology, RUB |
| **Semester** | Autumn 2026 |
| **Date** | 8 December 2026 |

## 1. Summary of flags

| Lab | Flag | Value | Main technique | Evidence |
|---|---|---|---|---|
| 1 | Stage 1 (console) | `flag{th1s_1s_th3_1st_st4g3!!}` | consoles + base64 | Fig. 1.5, 1.6 |
| 1 | Stage 2 (mspaint drawing) | `flag{G00d_BoY_good_girL}` | memdump + raw image render | Fig. 1.16-1.18, 1.F3 |
| 1 | Stage 3 (Important.rar) | `flag{w3ll_3rd_stage_was_easy}` | filescan, dumpfiles, hashdump | Fig. 1.11-1.13, 1.F1 |
| 2 | Stage 1 (environment) | `flag{w3lc0m3_T0_$T4g3_!_Of_L4B_2}` | envars + base64 | Fig. 2.4, 2.5 |
| 2 | Stage 2 (KeePass) | `flag{w0w_th1s_1s_Th3_SeC0nD_ST4g3_!!}` | filescan, dumpfiles, keepassxc | Fig. 2.10-2.12, 2.F1 |
| 2 | Stage 3 (MEGA zip) | `flag{oK_So_Now_St4g3_3_is_DoNE!!}` | chromehistory + SHA1(Lab 1 flag) | Fig. 2.13-2.16, 2.F2 |
| 3 | Single flag (two halves) | `inctf{0n3_h4lf_1s_n0t_3n0ugh}` | cmdline, dumpfiles, XOR/base64, steghide | Fig. 3.9, 3.11, 3.12 |
| 4 | Single flag | `inctf{1_is_n0t_EQu4l_7o_2_bUt_th1s_d0s3nt_m4ke_s3ns3}` | mftparser (resident $DATA) | Fig. 4.7-4.9 |
| 5 | Stage 1 (IE history) | `flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}` | iehistory + base64 | Fig. 5.8, 5.9 |
| 5 | Stage 2 (RAR) | `flag{W1th_th1s_$taGe_2_1s_c0mPL3T3_!!}` | dumpfiles + unrar | Fig. 5.11, 5.F1 |

All ten flags for the five compulsory labs were recovered. Lab 6 (optional bonus) was not attempted.

## 2. Environment and method

- **Platform:** Kali Linux (x86_64). **Volatility 2.6.1** (Python 2) run through a wrapper (`~/.local/bin/volatility`) that executes `vol.py` in a Docker container (`memlabs-vol2`), because the `apt` package is not available on current Kali (Option B, containerised). `unrar`, `steghide` and `strings` are provided the same way.
- **Community plugins:** `github.com/superponible/volatility-plugins` cloned to `~/volatility-plugins` and loaded with `--plugins=` for `chromehistory`.
- **Other tools:** keepassxc-cli, 7-Zip, unzip, exiftool, sha1sum, base64, Python 3 (Pillow, NumPy) for my helper scripts in `tools/`.
- **Lab images:** downloaded from the MemLabs GitHub README links (MEGA) and extracted with 7-Zip. Hashes were recorded before analysis (Table 1).
- **Workflow:** for every lab I followed the Part B checklist: imageinfo -> pslist/pstree -> cmdscan/consoles -> envars -> filescan/dumpfiles -> hashdump -> mftparser -> browser history. I skipped steps only when they clearly did not apply, and I logged dead ends.
- **Evidence capture:** every command was run through `tools/evidence.py`. It runs the exact command shown, saves the complete output with start time, duration and exit code to `evidence/labN/NN.txt`, and renders a labelled terminal image of that output to `screenshots/labN/NN.png`. Matching lines are highlighted; very long outputs are shortened in the image, with a note pointing to the full text file.

**Table 1 - Memory images analysed**

| Image | Size (bytes) | MD5 | SHA-256 |
|---|---|---|---|
| MemoryDump_Lab1.raw | 1,073,676,288 | `b9fec1a443907d870cb32b048bda9380` | `88e708413898c98351d1a5a221799fc34460dfecb20e482ca5247b0b113b8cf2` |
| MemoryDump_Lab2.raw | 1,073,676,288 | `ddb337936a75153822baed718851716b` | `33d76b29683b38875d7a49bf91c23c58a72d0e1772e89f1b5ce19c25eccb9809` |
| MemoryDump_Lab3.raw | 1,048,510,464 | `ce4e7adc4efbf719888d2c87256d1da3` | `a43797b924f7de2629dc466f61e3c7edff1484e9ad6ac702bddd4c9d5f4be1e5` |
| MemoryDump_Lab4.raw | 1,073,676,288 | `d2bc2f671bcc9281de5f73993de04df3` | `3c6dc1567ad62bb4a0ed21b98ed2e20673fef12f5109fce131d89fd74e292352` |
| MemoryDump_Lab5.raw | 1,073,676,288 | `9dd6cb1134c9b018020bad44f27394db` | `08725b77ed2a447b128e12c031c17db4524f36920db791e27452b5d9165ff83a` |

## 3. Lab 1 - Beginner's Luck

> **Scenario:** A relative's PC crashed while she was doing several things at once. Recover her important files and work out what she was doing. **Profile used:** `Win7SP1x64`

### Flags

- Stage 1 (console): `flag{th1s_1s_th3_1st_st4g3!!}` (Fig. 1.5, 1.6)
- Stage 2 (mspaint drawing): `flag{G00d_BoY_good_girL}` (Fig. 1.16-1.18, 1.F3)
- Stage 3 (Important.rar): `flag{w3ll_3rd_stage_was_easy}` (Fig. 1.11-1.13, 1.F1)

### Investigation log

| # | Time | Command | What it showed |
|---|---|---|---|
| 1.1 | 01:05:32 | `volatility -f MemoryDump_Lab1.raw imageinfo` | Profile Win7SP1x64 suggested; image captured 2019-12-11 14:38 UTC. |
| 1.2 | 01:06:14 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 pslist` | User processes: cmd.exe (1984), mspaint.exe (2424), WinRAR.exe (1512). DumpIt.exe is the acquisition tool, not user activity. |
| 1.3 | 01:06:22 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 pstree` | Two explorer.exe instances: PID 604 (parent of cmd, mspaint and DumpIt) and PID 2504, started 14:37, parent of WinRAR. So a second user session was active, which fits Important.rar being in Alissa Simpson's Documents. DumpIt started last (14:37:54) and took the dump. |
| 1.4 | 01:06:31 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 cmdscan` | cmd.exe history shows one command: St4G3$1 (a script/program name, not the output). |
| 1.5 | 01:06:41 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 consoles` | The console screen buffer still holds the program output: a base64 string ZmxhZ3t0aDFz... |
| 1.6 | 01:06:52 | `echo ZmxhZ3t0aDFzXzFzX3RoM18xc3Rfc3Q0ZzMhIX0= \| base64 -d; echo` | Decodes to flag{th1s_1s_th3_1st_st4g3!!}. FLAG 1. **[FLAG]** |
| 1.7 | 01:10:26 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 envars > envars.txt; awk 'NR>2 {print $4}' envars.txt \| sort \| uniq -c \| sort -n \| head -30` | Dead end: the rarest variable names are only Windows Defender (MpConfig_*), PROMPT and OANOCACHE - all normal. No hidden value here. *[dead end]* |
| 1.8 | 01:07:01 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 cmdline -p 1512` | WinRAR was opened with C:\Users\Alissa Simpson\Documents\Important.rar. |
| 1.9 | 01:07:09 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -i important filescan.txt` | Important.rar has FILE_OBJECTs at physical offset 0x3fa3ebc0 (and two copies). |
| 1.10 | 01:07:22 | `mkdir -p rar && volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fa3ebc0 -D rar/ && cp rar/file.None.*.dat Important.rar && file Important.rar` | Extracted a valid RAR v5 archive from the cached data section. |
| 1.11 | 01:07:31 | `unrar x -p- -y Important.rar` | Archive comment: password is the NTLM hash (uppercase) of Alissa's account password. |
| 1.12 | 01:07:31 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 hashdump` | NTLM hash of "Alissa Simpson" = f4ff64c8baac57d22f22edc681055ba6. |
| 1.13 | 01:07:42 | `unrar x -y -pF4FF64C8BAAC57D22F22EDC681055BA6 Important.rar && file flag3.png` | Uppercase hash opens the archive; flag3.png contains flag{w3ll_3rd_stage_was_easy}. FLAG 2 (stage 3). **[FLAG]** |
| 1.14 | 01:07:42 | `volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 memdump -p 2424 -D . && ls -l 2424.dmp` | Dumped all addressable memory of mspaint.exe (PID 2424) to 2424.dmp. |
| 1.15 | 01:07:53 | `strings -a 2424.dmp \| grep -iE 'flag\{\|inctf\{' \| head; echo "[matches: $(strings -a 2424.dmp \| grep -ciE 'flag\{\|inctf\{')]"` | Dead end: the flag is not stored as text anywhere in mspaint memory - it was drawn, so it only exists as pixels. *[dead end]* |
| 1.16 | 01:08:04 | `python3 ../../tools/find_canvas.py 2424.dmp` | Found blocks that are mostly white with dark stroke pixels; autocorrelation gives a row width of 615 px. |
| 1.17 | 01:10:39 | `python3 ../../tools/render_canvas.py 2424.dmp 0x5d0000 615 700 mspaint_try1.png` | First attempt: the handwriting is visible but cut and wrapped, because 0x5d0000 is not the start of a canvas row. Two copies of the canvas are present. |
| 1.18 | 01:10:39 | `python3 ../../tools/render_canvas.py 2424.dmp 0x6c06d8 615 300 mspaint_canvas.png` | Moving the start 480 rows down and 150 px right (0x5a0000 + 480*2460 + 150*4 = 0x6c06d8) aligns a full copy; flipped vertically it reads flag{G00d_BoY_good_girL}. FLAG 3 (stage 2). **[FLAG]** |

### Forensic reasoning

**Flag 1 - why `consoles` and not just `cmdscan`.** `cmdscan` only shows the commands a user typed. Here that was `St4G3$1`, which is just the name of a program. The flag was what that program printed on the screen. `consoles` shows the whole text that was still on the command window, including the output. The window was still open when the memory was captured, so the text was still in memory, and that is where I found the base64 string.

**Flag 3 (Important.rar) - `filescan`, `dumpfiles` and `hashdump`.** `filescan` searches memory for file records, so it can find a file that a program had open. `dumpfiles` then copies that file out of the part of memory where Windows keeps recently used files. That gave me the RAR archive. The archive said its password was Alissa's NTLM hash. `hashdump` reads the Windows password store (the SAM and SYSTEM registry hives) from memory and prints each user's hash. I did not need to crack anything, because the hash itself was the password.

**Flag 2 (Paint drawing) - `memdump`.** The drawing was never saved as a file, so `filescan` and `dumpfiles` could not find it. Searching for text with `strings` also failed, because a drawing is made of pixels, not letters. `memdump` saves all the memory used by the Paint program, and that includes the picture being drawn. When I displayed those bytes as an image 615 pixels wide and flipped it upside down (Windows stores bitmaps bottom row first), the handwritten flag appeared. This is the same as opening the dump in GIMP as "Raw image data".

### Evidence (screenshots)

**Figure 1.1 - imageinfo - identify the OS profile** (full output: `evidence/lab1/01.txt`)

![Figure 1.1](screenshots/lab1/01.png)

**Figure 1.2 - pslist - running processes** (full output: `evidence/lab1/02.txt`)

![Figure 1.2](screenshots/lab1/02.png)

**Figure 1.3 - pstree - parent/child relationships** (full output: `evidence/lab1/03.txt`)

![Figure 1.3](screenshots/lab1/03.png)

**Figure 1.4 - cmdscan - command history buffers** (full output: `evidence/lab1/04.txt`)

![Figure 1.4](screenshots/lab1/04.png)

**Figure 1.5 - consoles - full console screen buffer** (full output: `evidence/lab1/05.txt`)

![Figure 1.5](screenshots/lab1/05.png)

**Figure 1.6 - Decode the base64 string -> FLAG 1** (full output: `evidence/lab1/06.txt`)

![Figure 1.6](screenshots/lab1/06.png)

**Figure 1.7 - envars - variable names ranked by rarity (dead end)** (full output: `evidence/lab1/07.txt`)

![Figure 1.7](screenshots/lab1/07.png)

**Figure 1.8 - cmdline - what WinRAR had open** (full output: `evidence/lab1/08.txt`)

![Figure 1.8](screenshots/lab1/08.png)

**Figure 1.9 - filescan - locate Important.rar** (full output: `evidence/lab1/09.txt`)

![Figure 1.9](screenshots/lab1/09.png)

**Figure 1.10 - dumpfiles - extract Important.rar from memory** (full output: `evidence/lab1/10.txt`)

![Figure 1.10](screenshots/lab1/10.png)

**Figure 1.11 - Try to open the archive (no password)** (full output: `evidence/lab1/11.txt`)

![Figure 1.11](screenshots/lab1/11.png)

**Figure 1.12 - hashdump - recover account NTLM hashes** (full output: `evidence/lab1/12.txt`)

![Figure 1.12](screenshots/lab1/12.png)

**Figure 1.13 - Unlock Important.rar with UPPERCASE NTLM hash -> FLAG 2** (full output: `evidence/lab1/13.txt`)

![Figure 1.13](screenshots/lab1/13.png)

**Figure 1.14 - memdump - dump the mspaint.exe process memory** (full output: `evidence/lab1/14.txt`)

![Figure 1.14](screenshots/lab1/14.png)

**Figure 1.15 - strings search of mspaint memory for a flag (dead end)** (full output: `evidence/lab1/15.txt`)

![Figure 1.15](screenshots/lab1/15.png)

**Figure 1.16 - Search mspaint memory for a raw bitmap canvas** (full output: `evidence/lab1/16.txt`)

![Figure 1.16](screenshots/lab1/16.png)

**Figure 1.17 - First render attempt at the first candidate block (wrapped/misaligned)** (full output: `evidence/lab1/17.txt`)

![Figure 1.17](screenshots/lab1/17.png)

**Figure 1.18 - Re-render aligned to a row start (x-offset 150 px, 480 rows in) -> FLAG 3** (full output: `evidence/lab1/18.txt`)

![Figure 1.18](screenshots/lab1/18.png)

**Figure 1.F1 - flag3.png extracted from Important.rar (Figure 1.13)**

![Figure 1.F1](work/lab1/flag3.png)

**Figure 1.F2 - First render attempt - misaligned (Figure 1.17)**

![Figure 1.F2](work/lab1/mspaint_try1.png)

**Figure 1.F3 - mspaint canvas rendered from raw process memory, aligned and flipped (Figure 1.18)**

![Figure 1.F3](work/lab1/mspaint_canvas.png)


## 4. Lab 2 - A New World

> **Scenario:** A Windows 7 image with an active password manager (KeePass) and browser (Chrome) session. Three flags; one needs a flag from Lab 1. **Profile used:** `Win7SP1x64`

### Flags

- Stage 1 (environment): `flag{w3lc0m3_T0_$T4g3_!_Of_L4B_2}` (Fig. 2.4, 2.5)
- Stage 2 (KeePass): `flag{w0w_th1s_1s_Th3_SeC0nD_ST4g3_!!}` (Fig. 2.10-2.12, 2.F1)
- Stage 3 (MEGA zip): `flag{oK_So_Now_St4g3_3_is_DoNE!!}` (Fig. 2.13-2.16, 2.F2)

### Investigation log

| # | Time | Command | What it showed |
|---|---|---|---|
| 2.1 | 01:08:09 | `volatility -f MemoryDump_Lab2.raw imageinfo` | Profile Win7SP1x64; image time 2019-12-14 10:38 UTC. |
| 2.2 | 01:08:38 | `volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 pslist` | chrome.exe (several), KeePass.exe (3008) and notepad.exe (3260) are the interesting user processes. |
| 2.3 | 01:08:46 | `volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 cmdscan ; volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 consoles` | Dead end: cmd.exe history has one entry, "Nothing here kids :)" - a deliberate taunt. The other console is DumpIt. *[dead end]* |
| 2.4 | 01:09:07 | `volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 envars \| grep -i NEW_TMP \| head -8` | Every process inherits NEW_TMP = C:\Windows\ZmxhZ3t3M2xj... - a base64 string disguised as a path. |
| 2.5 | 01:09:20 | `echo ZmxhZ3t3M2xjMG0zX1QwXyRUNGczXyFfT2ZfTDRCXzJ9 \| base64 -d; echo` | Decodes to flag{w3lc0m3_T0_$T4g3_!_Of_L4B_2}. FLAG 1. **[FLAG]** |
| 2.6 | 01:09:20 | `volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 cmdline -p 3008,3260` | KeePass.exe (3008) was launched with C:\Users\SmartNet\Secrets\Hidden.kdbx, and notepad.exe (3260) was also pointed at the same .kdbx file. |
| 2.7 | 01:09:29 | `volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -iE 'kdbx\|password' filescan.txt` | Hidden.kdbx in C:\Users\SmartNet\Secrets and Password.png in Alissa's Pictures. |
| 2.8 | 01:09:44 | `mkdir -p kdbx && volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fb112a0 -D kdbx/ && cp kdbx/file.None.*.dat Hidden.kdbx && file Hidden.kdbx` | Hidden.kdbx extracted; file identifies it as a KeePass 2.x database. |
| 2.9 | 01:09:52 | `volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 hashdump` | Windows hashes do not open the database - KeePass uses its own master password. |
| 2.10 | 01:10:03 | `mkdir -p png && volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fce1c70 -D png/ && cp png/file.None.*.dat Password.png && file Password.png` | Password.png extracted; the bottom-right corner reads "Psst!! password is P4SSw0rd_123". |
| 2.11 | 01:10:11 | `echo 'P4SSw0rd_123' \| keepassxc-cli ls -R Hidden.kdbx` | Master password works; database has a Recycle Bin group with an entry called "Sabka Baap". |
| 2.12 | 01:10:11 | `echo 'P4SSw0rd_123' \| keepassxc-cli show -s Hidden.kdbx 'Recycle Bin/Sabka Baap'` | Deleted entry's password field is flag{w0w_th1s_1s_Th3_SeC0nD_ST4g3_!!}. FLAG 2. **[FLAG]** |
| 2.13 | 01:10:11 | `volatility --plugins=$HOME/volatility-plugins -f MemoryDump_Lab2.raw --profile=Win7SP1x64 chromehistory > chromehistory.txt; head -4 chromehistory.txt; grep -iE "mega\|drive" chromehistory.txt` | Chrome history contains a MEGA folder link https://mega.nz/#F!TrgSQQTS!H0ZrUzF0B-ZKNM3y9E76lg. |
| 2.14 | 01:10:22 | `ls -l Important.zip; unzip -z Important.zip` | Downloaded Important.zip from that MEGA folder; its comment gives the password rule. |
| 2.15 | 01:10:22 | `echo -n 'flag{w3ll_3rd_stage_was_easy}' \| sha1sum` | SHA1 of the Lab 1 stage-3 flag, lowercase hex = 6045dd90029719a039fd2d2ebcca718439dd100a. |
| 2.16 | 01:10:44 | `7z x -y -p6045dd90029719a039fd2d2ebcca718439dd100a Important.zip && file Important.png` | unzip first failed ("unsupported compression method 99" = AES encryption), so I used 7-Zip with the same password. Important.png shows flag{oK_So_Now_St4g3_3_is_DoNE!!}. FLAG 3. **[FLAG]** |

### Forensic reasoning

**Flag 1 - `envars`.** Every Windows program gets its own copy of the system settings called environment variables. `envars` prints these for each program. One variable, `NEW_TMP`, looked like a folder path, but the part after `C:\Windows\` was really a base64 string. It appeared in every program, which shows it was set for the whole system. Decoding it gave the flag.

**Flag 2 - the KeePass database.** `cmdline` showed that KeePass had been opened with `Hidden.kdbx`. `filescan` found where that file was in memory and `dumpfiles` copied it out. `hashdump` did not help here, because the KeePass master password is not the same as a Windows login password. The master password was written on another file in memory, `Password.png`. Inside the database the flag was in the **Recycle Bin** folder. KeePass does not delete entries straight away; it moves them to the Recycle Bin, so "deleted" data is still there.

**Flag 3 - how I made the zip password.** The community plugin `chromehistory` shows the websites visited in Chrome. One of them was a MEGA link, and from it I downloaded `Important.zip`. The zip's note said: *"Password is SHA1(stage-3-FLAG) from Lab-1. Password is in lowercase."* So I took the Lab 1 stage-3 flag exactly as it is, `flag{w3ll_3rd_stage_was_easy}`, with no extra newline (`echo -n`). I hashed it with **SHA-1** and used the result in **lowercase**: `6045dd90029719a039fd2d2ebcca718439dd100a`. That opened the zip.

### Evidence (screenshots)

**Figure 2.1 - imageinfo - identify the OS profile** (full output: `evidence/lab2/01.txt`)

![Figure 2.1](screenshots/lab2/01.png)

**Figure 2.2 - pslist - running processes** (full output: `evidence/lab2/02.txt`)

![Figure 2.2](screenshots/lab2/02.png)

**Figure 2.3 - cmdscan / consoles - terminal activity (dead end)** (full output: `evidence/lab2/03.txt`)

![Figure 2.3](screenshots/lab2/03.png)

**Figure 2.4 - envars - custom NEW_TMP variable** (full output: `evidence/lab2/04.txt`)

![Figure 2.4](screenshots/lab2/04.png)

**Figure 2.5 - Decode NEW_TMP value -> FLAG 1** (full output: `evidence/lab2/05.txt`)

![Figure 2.5](screenshots/lab2/05.png)

**Figure 2.6 - cmdline - KeePass opened Hidden.kdbx** (full output: `evidence/lab2/06.txt`)

![Figure 2.6](screenshots/lab2/06.png)

**Figure 2.7 - filescan - database and password image** (full output: `evidence/lab2/07.txt`)

![Figure 2.7](screenshots/lab2/07.png)

**Figure 2.8 - dumpfiles - extract Hidden.kdbx** (full output: `evidence/lab2/08.txt`)

![Figure 2.8](screenshots/lab2/08.png)

**Figure 2.9 - hashdump - account hashes (not the KeePass master password)** (full output: `evidence/lab2/09.txt`)

![Figure 2.9](screenshots/lab2/09.png)

**Figure 2.10 - dumpfiles - extract Password.png** (full output: `evidence/lab2/10.txt`)

![Figure 2.10](screenshots/lab2/10.png)

**Figure 2.11 - Open Hidden.kdbx with master password P4SSw0rd_123** (full output: `evidence/lab2/11.txt`)

![Figure 2.11](screenshots/lab2/11.png)

**Figure 2.12 - Recycle Bin entry "Sabka Baap" -> FLAG 2** (full output: `evidence/lab2/12.txt`)

![Figure 2.12](screenshots/lab2/12.png)

**Figure 2.13 - chromehistory (community plugin) - visited URLs** (full output: `evidence/lab2/13.txt`)

![Figure 2.13](screenshots/lab2/13.png)

**Figure 2.14 - Downloaded MEGA file - read the zip comment** (full output: `evidence/lab2/14.txt`)

![Figure 2.14](screenshots/lab2/14.png)

**Figure 2.15 - Derive password: SHA1 of Lab 1 stage-3 flag (lowercase hex)** (full output: `evidence/lab2/15.txt`)

![Figure 2.15](screenshots/lab2/15.png)

**Figure 2.16 - Unzip Important.zip -> FLAG 3** (full output: `evidence/lab2/16.txt`)

![Figure 2.16](screenshots/lab2/16.png)

**Figure 2.F1 - Password.png recovered with dumpfiles - the master password is in the bottom-right corner (Figure 2.10)**

![Figure 2.F1](work/lab2/Password.png)

**Figure 2.F2 - Important.png extracted from the MEGA zip (Figure 2.16)**

![Figure 2.F2](work/lab2/Important.png)


## 5. Lab 3 - The Evil's Den

> **Scenario:** A malicious script encrypted a secret. One flag split into two halves; the first half unlocks the second. Note-2 says the first half is the key to the second. **Profile used:** `Win7SP1x86_23418`

### Flags

- Single flag (two halves): `inctf{0n3_h4lf_1s_n0t_3n0ugh}` (Fig. 3.9, 3.11, 3.12)

### Investigation log

| # | Time | Command | What it showed |
|---|---|---|---|
| 3.1 | 01:05:32 | `volatility -f MemoryDump_Lab3.raw imageinfo` | This image is 32-bit: profile Win7SP1x86_23418. |
| 3.2 | 01:06:12 | `volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 pslist` | Two notepad.exe processes (3736, 3432) started seconds apart under explorer. |
| 3.3 | 01:06:21 | `volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 cmdscan ; volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 consoles` | Dead end: the only console is DumpIt's, and its history buffer holds unreadable residue, not user commands. *[dead end]* |
| 3.4 | 01:06:41 | `volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 cmdline \| grep -iA1 notepad` | Notepad had evilscript.py and vip.txt open from C:\Users\hello\Desktop. |
| 3.5 | 01:06:50 | `volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 filescan > filescan.txt; grep -iE 'evilscript\|vip\.txt\|\.jpe?g' filescan.txt \| grep -viE 'Windows\\\|Python27\|Program Files'` | Found evilscript.py.py, vip.txt and suspision1.jpeg on the Desktop; the other .jpg files are system/Python files. |
| 3.6 | 01:07:13 | `mkdir -p d && volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 dumpfiles -Q 0x000000003de1b5f0,0x000000003e727e50 -D d/ -n && ls d/` | Both files extracted with their original names (-n). |
| 3.7 | 01:07:21 | `tr -d '\000' < d/*evilscript.py.py*` | Script XORs each character of argv[1] with 3, base64-encodes it and writes vip.txt. |
| 3.8 | 01:07:21 | `tr -d '\000' < d/*vip.txt*; echo` | vip.txt = am1gd2V4M20wXGs3b2U= |
| 3.9 | 01:07:21 | `python3 ../../tools/reverse_evilscript.py d/*vip.txt*` | base64-decode then XOR with 3 gives the first half: inctf{0n3_h4lf |
| 3.10 | 01:07:21 | `mkdir -p j && volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 dumpfiles -Q 0x0000000004f34148 -D j/ && cp j/file.None.*.dat suspision1.jpeg && file suspision1.jpeg` | suspision1.jpeg extracted (256x197 JPEG) - the misspelt name stands out. |
| 3.11 | 01:07:29 | `steghide extract -sf suspision1.jpeg -p 'inctf{0n3_h4lf' -xf secret.txt -f && cat secret.txt; echo` | Using the first half as the steghide passphrase extracts the second half: _1s_n0t_3n0ugh} |
| 3.12 | 01:07:29 | `echo "inctf{0n3_h4lf$(cat secret.txt)"` | Complete flag: inctf{0n3_h4lf_1s_n0t_3n0ugh}. |

### Forensic reasoning

**What evilscript.py does (Figure 3.7).** The script takes a secret message. For each character it does an XOR with the number 3 (`ord(c) ^ 3`), which changes each letter into a different one. Then it encodes the result in base64 and saves it to `vip.txt`. In short: `vip.txt = base64( secret XOR 3 )`.

**How I reversed it (Figure 3.9, `tools/reverse_evilscript.py`).** I did the steps backwards. First I base64-decoded `am1gd2V4M20wXGs3b2U=`. Then I did XOR 3 again on every byte. Doing XOR with the same number twice gives back the original, because `(c ^ 3) ^ 3 = c`. The result was `inctf{0n3_h4lf`. For example, `'j'` is 0x6a, and 0x6a XOR 3 = 0x69, which is `'i'`.

**The second half.** I started with `cmdline` because it shows how each program was opened. Notepad's command line includes the file it opened, so it led straight to the script and its output. Then `filescan` for picture files on the Desktop found `suspision1.jpeg`, which stood out because of its odd name. The lab's Note-2 says the first half is needed for the second half, so I used `inctf{0n3_h4lf` as the steghide password. It gave me `_1s_n0t_3n0ugh}`.

### Evidence (screenshots)

**Figure 3.1 - imageinfo - identify the OS profile (32-bit)** (full output: `evidence/lab3/01.txt`)

![Figure 3.1](screenshots/lab3/01.png)

**Figure 3.2 - pslist - running processes** (full output: `evidence/lab3/02.txt`)

![Figure 3.2](screenshots/lab3/02.png)

**Figure 3.3 - cmdscan / consoles (dead end)** (full output: `evidence/lab3/03.txt`)

![Figure 3.3](screenshots/lab3/03.png)

**Figure 3.4 - cmdline - files opened in notepad** (full output: `evidence/lab3/04.txt`)

![Figure 3.4](screenshots/lab3/04.png)

**Figure 3.5 - filescan - locate script, output and images** (full output: `evidence/lab3/05.txt`)

![Figure 3.5](screenshots/lab3/05.png)

**Figure 3.6 - dumpfiles - extract evilscript.py and vip.txt** (full output: `evidence/lab3/06.txt`)

![Figure 3.6](screenshots/lab3/06.png)

**Figure 3.7 - Read the malicious script** (full output: `evidence/lab3/07.txt`)

![Figure 3.7](screenshots/lab3/07.png)

**Figure 3.8 - Read its output (vip.txt)** (full output: `evidence/lab3/08.txt`)

![Figure 3.8](screenshots/lab3/08.png)

**Figure 3.9 - Reverse the transformation -> first half** (full output: `evidence/lab3/09.txt`)

![Figure 3.9](screenshots/lab3/09.png)

**Figure 3.10 - dumpfiles - extract the out-of-place image suspision1.jpeg** (full output: `evidence/lab3/10.txt`)

![Figure 3.10](screenshots/lab3/10.png)

**Figure 3.11 - steghide with first half as passphrase -> second half** (full output: `evidence/lab3/11.txt`)

![Figure 3.11](screenshots/lab3/11.png)

**Figure 3.12 - Join the two halves -> FLAG** (full output: `evidence/lab3/12.txt`)

![Figure 3.12](screenshots/lab3/12.png)


## 6. Lab 4 - Obsession

> **Scenario:** Several desktop files, at least one deleted. One flag. **Profile used:** `Win7SP1x64`

### Flags

- Single flag: `inctf{1_is_n0t_EQu4l_7o_2_bUt_th1s_d0s3nt_m4ke_s3ns3}` (Fig. 4.7-4.9)

### Investigation log

| # | Time | Command | What it showed |
|---|---|---|---|
| 4.1 | 01:07:29 | `volatility -f MemoryDump_Lab4.raw imageinfo` | Profile Win7SP1x64; image captured 2019-06-29. |
| 4.2 | 01:08:00 | `volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 pslist` | Nothing obviously malicious - explorer, StikyNot, DumpIt, normal services. |
| 4.3 | 01:08:09 | `volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -i 'Desktop\\' filescan.txt \| grep -v desktop.ini` | Desktop files: galf.jpeg and Screenshot1.png (user eminem) and Important.txt (user SlimShady). |
| 4.4 | 01:08:21 | `mkdir -p g && volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003e8ad250 -D g/ && cp g/file.None.*.dat galf.jpeg && file galf.jpeg` | galf.jpeg ("flag" backwards) extracted as a 1500x844 JPEG. |
| 4.5 | 01:08:29 | `exiftool galf.jpeg \| grep -iE 'comment\|size\|type'; steghide extract -sf galf.jpeg -p '' -xf galf_hidden.txt -f; cat galf_hidden.txt; echo` | Dead end: steghide with an empty passphrase gives "Move on bro, there is nothing here :)". A deliberate decoy. *[dead end]* |
| 4.6 | 01:08:30 | `mkdir -p t && volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fc398d0 -D t/; echo "--- files written:"; ls -l t/` | dumpfiles finds a DataSectionObject pointer for Important.txt but writes 0 bytes - none of its cached pages are still resident. |
| 4.7 | 01:08:38 | `volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 mftparser > mftparser.txt; grep -n "Important.txt" mftparser.txt` | mftparser finds MFT record 60583 for Users\SlimShady\Desktop\Important.txt. |
| 4.8 | 01:09:06 | `grep -B22 -A20 'SlimShady.Desktop.Important.txt$' mftparser.txt \| sed -n '/MFT entry found/,$p'` | The record's $DATA attribute is resident - the file content is inside the MFT entry itself. |
| 4.9 | 01:09:06 | `python3 ../../tools/mft_data.py mftparser.txt Important.txt` | Removing the CR/LF padding gives inctf{1_is_n0t_EQu4l_7o_2_bUt_th1s_d0s3nt_m4ke_s3ns3}. FLAG. **[FLAG]** |

### Forensic reasoning

**The image dead end.** `galf.jpeg` is "flag" spelled backwards, so I checked it first with exiftool and steghide. It only said "Move on bro, there is nothing here :)". I still wrote it in my log. Recording a dead end shows that I checked the obvious lead and ruled it out, so another investigator does not have to repeat it, and my record of what I did stays complete.

**Why `dumpfiles` failed but `mftparser` worked.** `filescan` still listed `Important.txt`, because the file's record was still in memory. But `dumpfiles` does not read the hard disk. It can only copy a file's contents if Windows still has them cached in memory. Here `dumpfiles` found the file's record (Figure 4.6) but saved nothing, because the file had been deleted and its contents were no longer in memory. So a file appearing in a list does not mean its contents can be recovered. `mftparser` works differently. It looks for the NTFS Master File Table (MFT) entries in memory. Each MFT entry is a small record about one file. When a file is very small (under about 700 bytes), NTFS stores its contents **inside** the MFT entry itself. This is called a **resident** file. Important.txt was small enough, so its full text was inside the MFT entry, even after the file was deleted. The text had extra line breaks between the characters, and after removing them I had the flag.

### Evidence (screenshots)

**Figure 4.1 - imageinfo - identify the OS profile** (full output: `evidence/lab4/01.txt`)

![Figure 4.1](screenshots/lab4/01.png)

**Figure 4.2 - pslist - running processes** (full output: `evidence/lab4/02.txt`)

![Figure 4.2](screenshots/lab4/02.png)

**Figure 4.3 - filescan - files on users' Desktops** (full output: `evidence/lab4/03.txt`)

![Figure 4.3](screenshots/lab4/03.png)

**Figure 4.4 - dumpfiles - extract galf.jpeg (suspicious image)** (full output: `evidence/lab4/04.txt`)

![Figure 4.4](screenshots/lab4/04.png)

**Figure 4.5 - Steganography check on galf.jpeg (dead end)** (full output: `evidence/lab4/05.txt`)

![Figure 4.5](screenshots/lab4/05.png)

**Figure 4.6 - dumpfiles - try to extract Important.txt (fails)** (full output: `evidence/lab4/06.txt`)

![Figure 4.6](screenshots/lab4/06.png)

**Figure 4.7 - mftparser - parse resident MFT records** (full output: `evidence/lab4/07.txt`)

![Figure 4.7](screenshots/lab4/07.png)

**Figure 4.8 - MFT record for Important.txt with resident $DATA** (full output: `evidence/lab4/08.txt`)

![Figure 4.8](screenshots/lab4/08.png)

**Figure 4.9 - Rebuild $DATA and strip CR/LF -> FLAG** (full output: `evidence/lab4/09.txt`)

![Figure 4.9](screenshots/lab4/09.png)


## 7. Lab 5 - Black Tuesday

> **Scenario:** An archive manager was in use. Two flags; the first unlocks the second. **Profile used:** `Win7SP1x64`

### Flags

- Stage 1 (IE history): `flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}` (Fig. 5.8, 5.9)
- Stage 2 (RAR): `flag{W1th_th1s_$taGe_2_1s_c0mPL3T3_!!}` (Fig. 5.11, 5.F1)

### Investigation log

| # | Time | Command | What it showed |
|---|---|---|---|
| 5.1 | 01:09:07 | `volatility -f MemoryDump_Lab5.raw imageinfo` | Profile Win7SP1x64; image time 2019-12-20. |
| 5.2 | 01:09:37 | `volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 pslist` | WinRAR.exe (2924), notepad.exe and three 32-bit (WoW64) NOTEPAD.EXE processes. Nothing here identifies a flag on its own, so I widened the search. |
| 5.3 | 01:09:45 | `volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 cmdline -p 2924` | WinRAR opened C:\Users\SmartNet\Documents\SW1wb3J0YW50.rar. |
| 5.4 | 01:09:54 | `volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -iE '\.rar' filescan.txt` | Archive located at offset 0x3eed56f0. |
| 5.5 | 01:10:08 | `mkdir -p r && volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003eed56f0 -D r/ && cp r/file.None.*.dat SW1wb3J0YW50.rar && file SW1wb3J0YW50.rar; echo -n SW1wb3J0YW50 \| base64 -d; echo` | Extracted a RAR archive; the name itself is base64 for "Important". |
| 5.6 | 01:10:16 | `unrar x -p- -y SW1wb3J0YW50.rar` | Archive contents are encrypted - a password is needed. No brute force attempted. |
| 5.7 | 01:10:16 | `volatility --plugins=$HOME/volatility-plugins -f MemoryDump_Lab5.raw --profile=Win7SP1x64 chromehistory 2>&1 \| tail -5` | Dead end: chromehistory finds nothing - Chrome was not used on this machine. *[dead end]* |
| 5.8 | 01:10:26 | `volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 iehistory > iehistory.txt; grep -iE "Location" iehistory.txt \| grep -iE "\.bmp\|\.rar" \| sort -u` | IE/WinINet history shows .bmp files whose names are long base64 strings (two variants). |
| 5.9 | 01:10:49 | `for s in ZmxhZ3shIV93M0xMX2QwbjNfU3Q0ZzMtMV8wZl9MNEJfM19EMG4zXyEhfQ ZmxhZ3shIV93M0xMX2QwbjNfU3Q0ZzMtMV8wZl9MNEJfNV9EMG4zXyEhfQ; do echo "$s==" \| base64 -d 2>/dev/null; echo; done` | They decode to flags for "L4B_3" and "L4B_5". The Lab 5 one is FLAG 1: flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}. **[FLAG]** |
| 5.10 | 01:10:49 | `unrar x -y -p'flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_3_D0n3_!!}' SW1wb3J0YW50.rar` | Dead end: the L4B_3 variant is rejected as the password (a decoy). *[dead end]* |
| 5.11 | 01:10:49 | `unrar x -y -p'flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}' SW1wb3J0YW50.rar && file Stage2.png` | The L4B_5 flag opens the archive; Stage2.png shows flag{W1th_th1s_$taGe_2_1s_c0mPL3T3_!!}. FLAG 2. **[FLAG]** |

### Forensic reasoning

**Browser history plugin.** I used the built-in `iehistory` plugin because this computer used Internet Explorer, not Chrome. `chromehistory` found nothing (Figure 5.7). `iehistory` reads Internet Explorer's history records, which also list files opened through Windows Explorer, so they showed the pictures the user had opened.

**Reasoning.** The process list did not show anything suspicious, so I looked at the browser history next. It listed two `.bmp` files with very long, random-looking names. They were base64, and decoding them gave two almost identical flags, one for "L4B_3" and one for "L4B_5". The L4B_3 one did not open the archive (it was a trap). The L4B_5 one did. The archive's own name, `SW1wb3J0YW50`, is also base64 for "Important".

### Evidence (screenshots)

**Figure 5.1 - imageinfo - identify the OS profile** (full output: `evidence/lab5/01.txt`)

![Figure 5.1](screenshots/lab5/01.png)

**Figure 5.2 - pslist - running processes** (full output: `evidence/lab5/02.txt`)

![Figure 5.2](screenshots/lab5/02.png)

**Figure 5.3 - cmdline - what WinRAR had open** (full output: `evidence/lab5/03.txt`)

![Figure 5.3](screenshots/lab5/03.png)

**Figure 5.4 - filescan - locate the archive** (full output: `evidence/lab5/04.txt`)

![Figure 5.4](screenshots/lab5/04.png)

**Figure 5.5 - dumpfiles - extract SW1wb3J0YW50.rar** (full output: `evidence/lab5/05.txt`)

![Figure 5.5](screenshots/lab5/05.png)

**Figure 5.6 - Try to open the archive (password required)** (full output: `evidence/lab5/06.txt`)

![Figure 5.6](screenshots/lab5/06.png)

**Figure 5.7 - chromehistory - wrong browser for this image (dead end)** (full output: `evidence/lab5/07.txt`)

![Figure 5.7](screenshots/lab5/07.png)

**Figure 5.8 - iehistory - Internet Explorer / WinINet history** (full output: `evidence/lab5/08.txt`)

![Figure 5.8](screenshots/lab5/08.png)

**Figure 5.9 - Decode the long base64 filenames -> FLAG 1** (full output: `evidence/lab5/09.txt`)

![Figure 5.9](screenshots/lab5/09.png)

**Figure 5.10 - Wrong (Lab 3) variant as password (dead end)** (full output: `evidence/lab5/10.txt`)

![Figure 5.10](screenshots/lab5/10.png)

**Figure 5.11 - Correct Lab 5 flag as password -> FLAG 2** (full output: `evidence/lab5/11.txt`)

![Figure 5.11](screenshots/lab5/11.png)

**Figure 5.F1 - Stage2.png extracted from SW1wb3J0YW50.rar with the stage-1 flag (Figure 5.11)**

![Figure 5.F1](work/lab5/Stage2.png)

## 8. Lab 6 (optional bonus)

Not attempted.

## 9. Files submitted

- `Report.md` - this report
- `Investigation_Log.md` - every command in the order it was run, with timestamps
- `evidence/labN/NN.txt` - complete raw output of each command; `evidence/image_hashes.txt`
- `screenshots/labN/NN.png` - labelled screenshots referenced as Figure N.NN
- `work/labN/` - extracted artifacts (archives, images, KeePass DB)
- `tools/` - my helper scripts (evidence runner, evilscript reverser, MFT data decoder, canvas finder/renderer)
