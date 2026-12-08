# SWS405 Assignment 2 - Investigation Log (MemLabs Labs 1-5)

Every command below was run in `work/labN/` (memory image symlinked there). Full outputs: `evidence/labN/<step>.txt`.

## Lab 1 - Beginner's Luck  (profile `Win7SP1x64`)

**1.1 - imageinfo - identify the OS profile**  (2026-12-08 01:05:32, 42.4s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw imageinfo
```
> Profile Win7SP1x64 suggested; image captured 2019-12-11 14:38 UTC.

**1.2 - pslist - running processes**  (2026-12-08 01:06:14, 8.2s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 pslist
```
> User processes: cmd.exe (1984), mspaint.exe (2424), WinRAR.exe (1512). DumpIt.exe is the acquisition tool, not user activity.

**1.3 - pstree - parent/child relationships**  (2026-12-08 01:06:22, 8.3s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 pstree
```
> Two explorer.exe instances: PID 604 (parent of cmd, mspaint and DumpIt) and PID 2504, started 14:37, parent of WinRAR. So a second user session was active, which fits Important.rar being in Alissa Simpson's Documents. DumpIt started last (14:37:54) and took the dump.

**1.4 - cmdscan - command history buffers**  (2026-12-08 01:06:31, 10.2s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 cmdscan
```
> cmd.exe history shows one command: St4G3$1 (a script/program name, not the output).

**1.5 - consoles - full console screen buffer**  (2026-12-08 01:06:41, 10.8s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 consoles
```
> The console screen buffer still holds the program output: a base64 string ZmxhZ3t0aDFz...

**1.6 - Decode the base64 string -> FLAG 1**  (2026-12-08 01:06:52, 0.0s, exit 0)

```bash
echo ZmxhZ3t0aDFzXzFzX3RoM18xc3Rfc3Q0ZzMhIX0= | base64 -d; echo
```
> Decodes to flag{th1s_1s_th3_1st_st4g3!!}. FLAG 1.

**1.7 - envars - variable names ranked by rarity (dead end)**  (2026-12-08 01:10:26, 12.9s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 envars > envars.txt; awk 'NR>2 {print $4}' envars.txt | sort | uniq -c | sort -n | head -30
```
> Dead end: the rarest variable names are only Windows Defender (MpConfig_*), PROMPT and OANOCACHE - all normal. No hidden value here.

**1.8 - cmdline - what WinRAR had open**  (2026-12-08 01:07:01, 8.2s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 cmdline -p 1512
```
> WinRAR was opened with C:\Users\Alissa Simpson\Documents\Important.rar.

**1.9 - filescan - locate Important.rar**  (2026-12-08 01:07:09, 13.6s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -i important filescan.txt
```
> Important.rar has FILE_OBJECTs at physical offset 0x3fa3ebc0 (and two copies).

**1.10 - dumpfiles - extract Important.rar from memory**  (2026-12-08 01:07:22, 8.0s, exit 0)

```bash
mkdir -p rar && volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fa3ebc0 -D rar/ && cp rar/file.None.*.dat Important.rar && file Important.rar
```
> Extracted a valid RAR v5 archive from the cached data section.

**1.11 - Try to open the archive (no password)**  (2026-12-08 01:07:31, 0.4s, exit 11)

```bash
unrar x -p- -y Important.rar
```
> Archive comment: password is the NTLM hash (uppercase) of Alissa's account password.

**1.12 - hashdump - recover account NTLM hashes**  (2026-12-08 01:07:31, 10.7s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 hashdump
```
> NTLM hash of "Alissa Simpson" = f4ff64c8baac57d22f22edc681055ba6.

**1.13 - Unlock Important.rar with UPPERCASE NTLM hash -> FLAG 2**  (2026-12-08 01:07:42, 0.4s, exit 0)

```bash
unrar x -y -pF4FF64C8BAAC57D22F22EDC681055BA6 Important.rar && file flag3.png
```
> Uppercase hash opens the archive; flag3.png contains flag{w3ll_3rd_stage_was_easy}. FLAG 2 (stage 3).

**1.14 - memdump - dump the mspaint.exe process memory**  (2026-12-08 01:07:42, 10.9s, exit 0)

```bash
volatility -f MemoryDump_Lab1.raw --profile=Win7SP1x64 memdump -p 2424 -D . && ls -l 2424.dmp
```
> Dumped all addressable memory of mspaint.exe (PID 2424) to 2424.dmp.

**1.15 - strings search of mspaint memory for a flag (dead end)**  (2026-12-08 01:07:53, 11.5s, exit 0)

```bash
strings -a 2424.dmp | grep -iE 'flag\{|inctf\{' | head; echo "[matches: $(strings -a 2424.dmp | grep -ciE 'flag\{|inctf\{')]"
```
> Dead end: the flag is not stored as text anywhere in mspaint memory - it was drawn, so it only exists as pixels.

**1.16 - Search mspaint memory for a raw bitmap canvas**  (2026-12-08 01:08:04, 4.0s, exit 0)

```bash
python3 ../../tools/find_canvas.py 2424.dmp
```
> Found blocks that are mostly white with dark stroke pixels; autocorrelation gives a row width of 615 px.

**1.17 - First render attempt at the first candidate block (wrapped/misaligned)**  (2026-12-08 01:10:39, 0.1s, exit 0)

```bash
python3 ../../tools/render_canvas.py 2424.dmp 0x5d0000 615 700 mspaint_try1.png
```
> First attempt: the handwriting is visible but cut and wrapped, because 0x5d0000 is not the start of a canvas row. Two copies of the canvas are present.

**1.18 - Re-render aligned to a row start (x-offset 150 px, 480 rows in) -> FLAG 3**  (2026-12-08 01:10:39, 0.1s, exit 0)

```bash
python3 ../../tools/render_canvas.py 2424.dmp 0x6c06d8 615 300 mspaint_canvas.png
```
> Moving the start 480 rows down and 150 px right (0x5a0000 + 480*2460 + 150*4 = 0x6c06d8) aligns a full copy; flipped vertically it reads flag{G00d_BoY_good_girL}. FLAG 3 (stage 2).

## Lab 2 - A New World  (profile `Win7SP1x64`)

**2.1 - imageinfo - identify the OS profile**  (2026-12-08 01:08:09, 29.5s, exit 0)

```bash
volatility -f MemoryDump_Lab2.raw imageinfo
```
> Profile Win7SP1x64; image time 2019-12-14 10:38 UTC.

**2.2 - pslist - running processes**  (2026-12-08 01:08:38, 8.1s, exit 0)

```bash
volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 pslist
```
> chrome.exe (several), KeePass.exe (3008) and notepad.exe (3260) are the interesting user processes.

**2.3 - cmdscan / consoles - terminal activity (dead end)**  (2026-12-08 01:08:46, 20.5s, exit 0)

```bash
volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 cmdscan ; volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 consoles
```
> Dead end: cmd.exe history has one entry, "Nothing here kids :)" - a deliberate taunt. The other console is DumpIt.

**2.4 - envars - custom NEW_TMP variable**  (2026-12-08 01:09:07, 13.2s, exit 0)

```bash
volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 envars | grep -i NEW_TMP | head -8
```
> Every process inherits NEW_TMP = C:\Windows\ZmxhZ3t3M2xj... - a base64 string disguised as a path.

**2.5 - Decode NEW_TMP value -> FLAG 1**  (2026-12-08 01:09:20, 0.0s, exit 0)

```bash
echo ZmxhZ3t3M2xjMG0zX1QwXyRUNGczXyFfT2ZfTDRCXzJ9 | base64 -d; echo
```
> Decodes to flag{w3lc0m3_T0_$T4g3_!_Of_L4B_2}. FLAG 1.

**2.6 - cmdline - KeePass opened Hidden.kdbx**  (2026-12-08 01:09:20, 8.9s, exit 0)

```bash
volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 cmdline -p 3008,3260
```
> KeePass.exe (3008) was launched with C:\Users\SmartNet\Secrets\Hidden.kdbx, and notepad.exe (3260) was also pointed at the same .kdbx file.

**2.7 - filescan - database and password image**  (2026-12-08 01:09:29, 14.5s, exit 0)

```bash
volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -iE 'kdbx|password' filescan.txt
```
> Hidden.kdbx in C:\Users\SmartNet\Secrets and Password.png in Alissa's Pictures.

**2.8 - dumpfiles - extract Hidden.kdbx**  (2026-12-08 01:09:44, 8.0s, exit 0)

```bash
mkdir -p kdbx && volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fb112a0 -D kdbx/ && cp kdbx/file.None.*.dat Hidden.kdbx && file Hidden.kdbx
```
> Hidden.kdbx extracted; file identifies it as a KeePass 2.x database.

**2.9 - hashdump - account hashes (not the KeePass master password)**  (2026-12-08 01:09:52, 11.0s, exit 0)

```bash
volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 hashdump
```
> Windows hashes do not open the database - KeePass uses its own master password.

**2.10 - dumpfiles - extract Password.png**  (2026-12-08 01:10:03, 8.0s, exit 0)

```bash
mkdir -p png && volatility -f MemoryDump_Lab2.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fce1c70 -D png/ && cp png/file.None.*.dat Password.png && file Password.png
```
> Password.png extracted; the bottom-right corner reads "Psst!! password is P4SSw0rd_123".

**2.11 - Open Hidden.kdbx with master password P4SSw0rd_123**  (2026-12-08 01:10:11, 0.1s, exit 0)

```bash
echo 'P4SSw0rd_123' | keepassxc-cli ls -R Hidden.kdbx
```
> Master password works; database has a Recycle Bin group with an entry called "Sabka Baap".

**2.12 - Recycle Bin entry "Sabka Baap" -> FLAG 2**  (2026-12-08 01:10:11, 0.0s, exit 0)

```bash
echo 'P4SSw0rd_123' | keepassxc-cli show -s Hidden.kdbx 'Recycle Bin/Sabka Baap'
```
> Deleted entry's password field is flag{w0w_th1s_1s_Th3_SeC0nD_ST4g3_!!}. FLAG 2.

**2.13 - chromehistory (community plugin) - visited URLs**  (2026-12-08 01:10:11, 11.3s, exit 0)

```bash
volatility --plugins=$HOME/volatility-plugins -f MemoryDump_Lab2.raw --profile=Win7SP1x64 chromehistory > chromehistory.txt; head -4 chromehistory.txt; grep -iE "mega|drive" chromehistory.txt
```
> Chrome history contains a MEGA folder link https://mega.nz/#F!TrgSQQTS!H0ZrUzF0B-ZKNM3y9E76lg.

**2.14 - Downloaded MEGA file - read the zip comment**  (2026-12-08 01:10:22, 0.0s, exit 0)

```bash
ls -l Important.zip; unzip -z Important.zip
```
> Downloaded Important.zip from that MEGA folder; its comment gives the password rule.

**2.15 - Derive password: SHA1 of Lab 1 stage-3 flag (lowercase hex)**  (2026-12-08 01:10:22, 0.0s, exit 0)

```bash
echo -n 'flag{w3ll_3rd_stage_was_easy}' | sha1sum
```
> SHA1 of the Lab 1 stage-3 flag, lowercase hex = 6045dd90029719a039fd2d2ebcca718439dd100a.

**2.16 - Unzip Important.zip -> FLAG 3**  (2026-12-08 01:10:44, 0.0s, exit 0)

```bash
7z x -y -p6045dd90029719a039fd2d2ebcca718439dd100a Important.zip && file Important.png
```
> unzip first failed ("unsupported compression method 99" = AES encryption), so I used 7-Zip with the same password. Important.png shows flag{oK_So_Now_St4g3_3_is_DoNE!!}. FLAG 3.

## Lab 3 - The Evil's Den  (profile `Win7SP1x86_23418`)

**3.1 - imageinfo - identify the OS profile (32-bit)**  (2026-12-08 01:05:32, 39.9s, exit 0)

```bash
volatility -f MemoryDump_Lab3.raw imageinfo
```
> This image is 32-bit: profile Win7SP1x86_23418.

**3.2 - pslist - running processes**  (2026-12-08 01:06:12, 9.5s, exit 0)

```bash
volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 pslist
```
> Two notepad.exe processes (3736, 3432) started seconds apart under explorer.

**3.3 - cmdscan / consoles (dead end)**  (2026-12-08 01:06:21, 19.8s, exit 0)

```bash
volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 cmdscan ; volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 consoles
```
> Dead end: the only console is DumpIt's, and its history buffer holds unreadable residue, not user commands.

**3.4 - cmdline - files opened in notepad**  (2026-12-08 01:06:41, 9.0s, exit 0)

```bash
volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 cmdline | grep -iA1 notepad
```
> Notepad had evilscript.py and vip.txt open from C:\Users\hello\Desktop.

**3.5 - filescan - locate script, output and images**  (2026-12-08 01:06:50, 22.7s, exit 0)

```bash
volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 filescan > filescan.txt; grep -iE 'evilscript|vip\.txt|\.jpe?g' filescan.txt | grep -viE 'Windows\\|Python27|Program Files'
```
> Found evilscript.py.py, vip.txt and suspision1.jpeg on the Desktop; the other .jpg files are system/Python files.

**3.6 - dumpfiles - extract evilscript.py and vip.txt**  (2026-12-08 01:07:13, 7.7s, exit 0)

```bash
mkdir -p d && volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 dumpfiles -Q 0x000000003de1b5f0,0x000000003e727e50 -D d/ -n && ls d/
```
> Both files extracted with their original names (-n).

**3.7 - Read the malicious script**  (2026-12-08 01:07:21, 0.0s, exit 0)

```bash
tr -d '\000' < d/*evilscript.py.py*
```
> Script XORs each character of argv[1] with 3, base64-encodes it and writes vip.txt.

**3.8 - Read its output (vip.txt)**  (2026-12-08 01:07:21, 0.0s, exit 0)

```bash
tr -d '\000' < d/*vip.txt*; echo
```
> vip.txt = am1gd2V4M20wXGs3b2U=

**3.9 - Reverse the transformation -> first half**  (2026-12-08 01:07:21, 0.0s, exit 0)

```bash
python3 ../../tools/reverse_evilscript.py d/*vip.txt*
```
> base64-decode then XOR with 3 gives the first half: inctf{0n3_h4lf

**3.10 - dumpfiles - extract the out-of-place image suspision1.jpeg**  (2026-12-08 01:07:21, 8.0s, exit 0)

```bash
mkdir -p j && volatility -f MemoryDump_Lab3.raw --profile=Win7SP1x86_23418 dumpfiles -Q 0x0000000004f34148 -D j/ && cp j/file.None.*.dat suspision1.jpeg && file suspision1.jpeg
```
> suspision1.jpeg extracted (256x197 JPEG) - the misspelt name stands out.

**3.11 - steghide with first half as passphrase -> second half**  (2026-12-08 01:07:29, 0.4s, exit 0)

```bash
steghide extract -sf suspision1.jpeg -p 'inctf{0n3_h4lf' -xf secret.txt -f && cat secret.txt; echo
```
> Using the first half as the steghide passphrase extracts the second half: _1s_n0t_3n0ugh}

**3.12 - Join the two halves -> FLAG**  (2026-12-08 01:07:29, 0.0s, exit 0)

```bash
echo "inctf{0n3_h4lf$(cat secret.txt)"
```
> Complete flag: inctf{0n3_h4lf_1s_n0t_3n0ugh}.

## Lab 4 - Obsession  (profile `Win7SP1x64`)

**4.1 - imageinfo - identify the OS profile**  (2026-12-08 01:07:29, 31.1s, exit 0)

```bash
volatility -f MemoryDump_Lab4.raw imageinfo
```
> Profile Win7SP1x64; image captured 2019-06-29.

**4.2 - pslist - running processes**  (2026-12-08 01:08:00, 8.2s, exit 0)

```bash
volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 pslist
```
> Nothing obviously malicious - explorer, StikyNot, DumpIt, normal services.

**4.3 - filescan - files on users' Desktops**  (2026-12-08 01:08:09, 12.5s, exit 0)

```bash
volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -i 'Desktop\\' filescan.txt | grep -v desktop.ini
```
> Desktop files: galf.jpeg and Screenshot1.png (user eminem) and Important.txt (user SlimShady).

**4.4 - dumpfiles - extract galf.jpeg (suspicious image)**  (2026-12-08 01:08:21, 8.0s, exit 0)

```bash
mkdir -p g && volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003e8ad250 -D g/ && cp g/file.None.*.dat galf.jpeg && file galf.jpeg
```
> galf.jpeg ("flag" backwards) extracted as a 1500x844 JPEG.

**4.5 - Steganography check on galf.jpeg (dead end)**  (2026-12-08 01:08:29, 0.8s, exit 0)

```bash
exiftool galf.jpeg | grep -iE 'comment|size|type'; steghide extract -sf galf.jpeg -p '' -xf galf_hidden.txt -f; cat galf_hidden.txt; echo
```
> Dead end: steghide with an empty passphrase gives "Move on bro, there is nothing here :)". A deliberate decoy.

**4.6 - dumpfiles - try to extract Important.txt (fails)**  (2026-12-08 01:08:30, 8.0s, exit 0)

```bash
mkdir -p t && volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003fc398d0 -D t/; echo "--- files written:"; ls -l t/
```
> dumpfiles finds a DataSectionObject pointer for Important.txt but writes 0 bytes - none of its cached pages are still resident.

**4.7 - mftparser - parse resident MFT records**  (2026-12-08 01:08:38, 28.4s, exit 0)

```bash
volatility -f MemoryDump_Lab4.raw --profile=Win7SP1x64 mftparser > mftparser.txt; grep -n "Important.txt" mftparser.txt
```
> mftparser finds MFT record 60583 for Users\SlimShady\Desktop\Important.txt.

**4.8 - MFT record for Important.txt with resident $DATA**  (2026-12-08 01:09:06, 0.0s, exit 0)

```bash
grep -B22 -A20 'SlimShady.Desktop.Important.txt$' mftparser.txt | sed -n '/MFT entry found/,$p'
```
> The record's $DATA attribute is resident - the file content is inside the MFT entry itself.

**4.9 - Rebuild $DATA and strip CR/LF -> FLAG**  (2026-12-08 01:09:06, 0.1s, exit 0)

```bash
python3 ../../tools/mft_data.py mftparser.txt Important.txt
```
> Removing the CR/LF padding gives inctf{1_is_n0t_EQu4l_7o_2_bUt_th1s_d0s3nt_m4ke_s3ns3}. FLAG.

## Lab 5 - Black Tuesday  (profile `Win7SP1x64`)

**5.1 - imageinfo - identify the OS profile**  (2026-12-08 01:09:07, 30.5s, exit 0)

```bash
volatility -f MemoryDump_Lab5.raw imageinfo
```
> Profile Win7SP1x64; image time 2019-12-20.

**5.2 - pslist - running processes**  (2026-12-08 01:09:37, 8.1s, exit 0)

```bash
volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 pslist
```
> WinRAR.exe (2924), notepad.exe and three 32-bit (WoW64) NOTEPAD.EXE processes. Nothing here identifies a flag on its own, so I widened the search.

**5.3 - cmdline - what WinRAR had open**  (2026-12-08 01:09:45, 8.4s, exit 0)

```bash
volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 cmdline -p 2924
```
> WinRAR opened C:\Users\SmartNet\Documents\SW1wb3J0YW50.rar.

**5.4 - filescan - locate the archive**  (2026-12-08 01:09:54, 13.9s, exit 0)

```bash
volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 filescan > filescan.txt; grep -iE '\.rar' filescan.txt
```
> Archive located at offset 0x3eed56f0.

**5.5 - dumpfiles - extract SW1wb3J0YW50.rar**  (2026-12-08 01:10:08, 8.0s, exit 0)

```bash
mkdir -p r && volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 dumpfiles -Q 0x000000003eed56f0 -D r/ && cp r/file.None.*.dat SW1wb3J0YW50.rar && file SW1wb3J0YW50.rar; echo -n SW1wb3J0YW50 | base64 -d; echo
```
> Extracted a RAR archive; the name itself is base64 for "Important".

**5.6 - Try to open the archive (password required)**  (2026-12-08 01:10:16, 0.4s, exit 11)

```bash
unrar x -p- -y SW1wb3J0YW50.rar
```
> Archive contents are encrypted - a password is needed. No brute force attempted.

**5.7 - chromehistory - wrong browser for this image (dead end)**  (2026-12-08 01:10:16, 10.3s, exit 0)

```bash
volatility --plugins=$HOME/volatility-plugins -f MemoryDump_Lab5.raw --profile=Win7SP1x64 chromehistory 2>&1 | tail -5
```
> Dead end: chromehistory finds nothing - Chrome was not used on this machine.

**5.8 - iehistory - Internet Explorer / WinINet history**  (2026-12-08 01:10:26, 22.0s, exit 0)

```bash
volatility -f MemoryDump_Lab5.raw --profile=Win7SP1x64 iehistory > iehistory.txt; grep -iE "Location" iehistory.txt | grep -iE "\.bmp|\.rar" | sort -u
```
> IE/WinINet history shows .bmp files whose names are long base64 strings (two variants).

**5.9 - Decode the long base64 filenames -> FLAG 1**  (2026-12-08 01:10:49, 0.0s, exit 0)

```bash
for s in ZmxhZ3shIV93M0xMX2QwbjNfU3Q0ZzMtMV8wZl9MNEJfM19EMG4zXyEhfQ ZmxhZ3shIV93M0xMX2QwbjNfU3Q0ZzMtMV8wZl9MNEJfNV9EMG4zXyEhfQ; do echo "$s==" | base64 -d 2>/dev/null; echo; done
```
> They decode to flags for "L4B_3" and "L4B_5". The Lab 5 one is FLAG 1: flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}.

**5.10 - Wrong (Lab 3) variant as password (dead end)**  (2026-12-08 01:10:49, 0.4s, exit 11)

```bash
unrar x -y -p'flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_3_D0n3_!!}' SW1wb3J0YW50.rar
```
> Dead end: the L4B_3 variant is rejected as the password (a decoy).

**5.11 - Correct Lab 5 flag as password -> FLAG 2**  (2026-12-08 01:10:49, 0.4s, exit 0)

```bash
unrar x -y -p'flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}' SW1wb3J0YW50.rar && file Stage2.png
```
> The L4B_5 flag opens the archive; Stage2.png shows flag{W1th_th1s_$taGe_2_1s_c0mPL3T3_!!}. FLAG 2.
