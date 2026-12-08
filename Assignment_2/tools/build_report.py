#!/usr/bin/env python3
"""build_report.py - assembles Report.html (and Investigation_Log.md) from evidence/ and screenshots/."""
import json, os, html, shutil

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
E = html.escape

def log(lab):
    return json.load(open(os.path.join(ROOT, 'evidence', f'lab{lab}', 'log.json')))

# What each step showed (my notes for the investigation log)
NOTES = {
1: {
 '01': 'Profile Win7SP1x64 suggested; image captured 2019-12-11 14:38 UTC.',
 '02': 'User processes: cmd.exe (1984), mspaint.exe (2424), WinRAR.exe (1512). DumpIt.exe is the acquisition tool, not user activity.',
 '03': 'Two explorer.exe instances: PID 604 (parent of cmd, mspaint and DumpIt) and PID 2504, started 14:37, parent of WinRAR. So a second user session was active, which fits Important.rar being in Alissa Simpson\'s Documents. DumpIt started last (14:37:54) and took the dump.',
 '04': 'cmd.exe history shows one command: St4G3$1 (a script/program name, not the output).',
 '05': 'The console screen buffer still holds the program output: a base64 string ZmxhZ3t0aDFz...',
 '06': 'Decodes to flag{th1s_1s_th3_1st_st4g3!!}. FLAG 1.',
 '07': 'Dead end: the rarest variable names are only Windows Defender (MpConfig_*), PROMPT and OANOCACHE - all normal. No hidden value here.',
 '08': 'WinRAR was opened with C:\\Users\\Alissa Simpson\\Documents\\Important.rar.',
 '09': 'Important.rar has FILE_OBJECTs at physical offset 0x3fa3ebc0 (and two copies).',
 '10': 'Extracted a valid RAR v5 archive from the cached data section.',
 '11': 'Archive comment: password is the NTLM hash (uppercase) of Alissa\'s account password.',
 '12': 'NTLM hash of "Alissa Simpson" = f4ff64c8baac57d22f22edc681055ba6.',
 '13': 'Uppercase hash opens the archive; flag3.png contains flag{w3ll_3rd_stage_was_easy}. FLAG 2 (stage 3).',
 '14': 'Dumped all addressable memory of mspaint.exe (PID 2424) to 2424.dmp.',
 '15': 'Dead end: the flag is not stored as text anywhere in mspaint memory - it was drawn, so it only exists as pixels.',
 '16': 'Found blocks that are mostly white with dark stroke pixels; autocorrelation gives a row width of 615 px.',
 '17': 'First attempt: the handwriting is visible but cut and wrapped, because 0x5d0000 is not the start of a canvas row. Two copies of the canvas are present.',
 '18': 'Moving the start 480 rows down and 150 px right (0x5a0000 + 480*2460 + 150*4 = 0x6c06d8) aligns a full copy; flipped vertically it reads flag{G00d_BoY_good_girL}. FLAG 3 (stage 2).',
},
2: {
 '01': 'Profile Win7SP1x64; image time 2019-12-14 10:38 UTC.',
 '02': 'chrome.exe (several), KeePass.exe (3008) and notepad.exe (3260) are the interesting user processes.',
 '03': 'Dead end: cmd.exe history has one entry, "Nothing here kids :)" - a deliberate taunt. The other console is DumpIt.',
 '04': 'Every process inherits NEW_TMP = C:\\Windows\\ZmxhZ3t3M2xj... - a base64 string disguised as a path.',
 '05': 'Decodes to flag{w3lc0m3_T0_$T4g3_!_Of_L4B_2}. FLAG 1.',
 '06': 'KeePass.exe (3008) was launched with C:\\Users\\SmartNet\\Secrets\\Hidden.kdbx, and notepad.exe (3260) was also pointed at the same .kdbx file.',
 '07': 'Hidden.kdbx in C:\\Users\\SmartNet\\Secrets and Password.png in Alissa\'s Pictures.',
 '08': 'Hidden.kdbx extracted; file identifies it as a KeePass 2.x database.',
 '09': 'Windows hashes do not open the database - KeePass uses its own master password.',
 '10': 'Password.png extracted; the bottom-right corner reads "Psst!! password is P4SSw0rd_123".',
 '11': 'Master password works; database has a Recycle Bin group with an entry called "Sabka Baap".',
 '12': 'Deleted entry\'s password field is flag{w0w_th1s_1s_Th3_SeC0nD_ST4g3_!!}. FLAG 2.',
 '13': 'Chrome history contains a MEGA folder link https://mega.nz/#F!TrgSQQTS!H0ZrUzF0B-ZKNM3y9E76lg.',
 '14': 'Downloaded Important.zip from that MEGA folder; its comment gives the password rule.',
 '15': 'SHA1 of the Lab 1 stage-3 flag, lowercase hex = 6045dd90029719a039fd2d2ebcca718439dd100a.',
 '16': 'unzip first failed ("unsupported compression method 99" = AES encryption), so I used 7-Zip with the same password. Important.png shows flag{oK_So_Now_St4g3_3_is_DoNE!!}. FLAG 3.',
},
3: {
 '01': 'This image is 32-bit: profile Win7SP1x86_23418.',
 '02': 'Two notepad.exe processes (3736, 3432) started seconds apart under explorer.',
 '03': 'Dead end: the only console is DumpIt\'s, and its history buffer holds unreadable residue, not user commands.',
 '04': 'Notepad had evilscript.py and vip.txt open from C:\\Users\\hello\\Desktop.',
 '05': 'Found evilscript.py.py, vip.txt and suspision1.jpeg on the Desktop; the other .jpg files are system/Python files.',
 '06': 'Both files extracted with their original names (-n).',
 '07': 'Script XORs each character of argv[1] with 3, base64-encodes it and writes vip.txt.',
 '08': 'vip.txt = am1gd2V4M20wXGs3b2U=',
 '09': 'base64-decode then XOR with 3 gives the first half: inctf{0n3_h4lf',
 '10': 'suspision1.jpeg extracted (256x197 JPEG) - the misspelt name stands out.',
 '11': 'Using the first half as the steghide passphrase extracts the second half: _1s_n0t_3n0ugh}',
 '12': 'Complete flag: inctf{0n3_h4lf_1s_n0t_3n0ugh}.',
},
4: {
 '01': 'Profile Win7SP1x64; image captured 2019-06-29.',
 '02': 'Nothing obviously malicious - explorer, StikyNot, DumpIt, normal services.',
 '03': 'Desktop files: galf.jpeg and Screenshot1.png (user eminem) and Important.txt (user SlimShady).',
 '04': 'galf.jpeg ("flag" backwards) extracted as a 1500x844 JPEG.',
 '05': 'Dead end: steghide with an empty passphrase gives "Move on bro, there is nothing here :)". A deliberate decoy.',
 '06': 'dumpfiles finds a DataSectionObject pointer for Important.txt but writes 0 bytes - none of its cached pages are still resident.',
 '07': 'mftparser finds MFT record 60583 for Users\\SlimShady\\Desktop\\Important.txt.',
 '08': 'The record\'s $DATA attribute is resident - the file content is inside the MFT entry itself.',
 '09': 'Removing the CR/LF padding gives inctf{1_is_n0t_EQu4l_7o_2_bUt_th1s_d0s3nt_m4ke_s3ns3}. FLAG.',
},
5: {
 '01': 'Profile Win7SP1x64; image time 2019-12-20.',
 '02': 'WinRAR.exe (2924), notepad.exe and three 32-bit (WoW64) NOTEPAD.EXE processes. Nothing here identifies a flag on its own, so I widened the search.',
 '03': 'WinRAR opened C:\\Users\\SmartNet\\Documents\\SW1wb3J0YW50.rar.',
 '04': 'Archive located at offset 0x3eed56f0.',
 '05': 'Extracted a RAR archive; the name itself is base64 for "Important".',
 '06': 'Archive contents are encrypted - a password is needed. No brute force attempted.',
 '07': 'Dead end: chromehistory finds nothing - Chrome was not used on this machine.',
 '08': 'IE/WinINet history shows .bmp files whose names are long base64 strings (two variants).',
 '09': 'They decode to flags for "L4B_3" and "L4B_5". The Lab 5 one is FLAG 1: flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}.',
 '10': 'Dead end: the L4B_3 variant is rejected as the password (a decoy).',
 '11': 'The L4B_5 flag opens the archive; Stage2.png shows flag{W1th_th1s_$taGe_2_1s_c0mPL3T3_!!}. FLAG 2.',
},
}

FLAGS = [
 (1, 'Stage 1 (console)', 'flag{th1s_1s_th3_1st_st4g3!!}', 'consoles + base64', '1.5, 1.6'),
 (1, 'Stage 2 (mspaint drawing)', 'flag{G00d_BoY_good_girL}', 'memdump + raw image render', '1.16-1.18, 1.F3'),
 (1, 'Stage 3 (Important.rar)', 'flag{w3ll_3rd_stage_was_easy}', 'filescan, dumpfiles, hashdump', '1.11-1.13, 1.F1'),
 (2, 'Stage 1 (environment)', 'flag{w3lc0m3_T0_$T4g3_!_Of_L4B_2}', 'envars + base64', '2.4, 2.5'),
 (2, 'Stage 2 (KeePass)', 'flag{w0w_th1s_1s_Th3_SeC0nD_ST4g3_!!}', 'filescan, dumpfiles, keepassxc', '2.10-2.12, 2.F1'),
 (2, 'Stage 3 (MEGA zip)', 'flag{oK_So_Now_St4g3_3_is_DoNE!!}', 'chromehistory + SHA1(Lab 1 flag)', '2.13-2.16, 2.F2'),
 (3, 'Single flag (two halves)', 'inctf{0n3_h4lf_1s_n0t_3n0ugh}', 'cmdline, dumpfiles, XOR/base64, steghide', '3.9, 3.11, 3.12'),
 (4, 'Single flag', 'inctf{1_is_n0t_EQu4l_7o_2_bUt_th1s_d0s3nt_m4ke_s3ns3}', 'mftparser (resident $DATA)', '4.7-4.9'),
 (5, 'Stage 1 (IE history)', 'flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}', 'iehistory + base64', '5.8, 5.9'),
 (5, 'Stage 2 (RAR)', 'flag{W1th_th1s_$taGe_2_1s_c0mPL3T3_!!}', 'dumpfiles + unrar', '5.11, 5.F1'),
]

LABS = {
1: dict(name='Beginner\'s Luck', prof='Win7SP1x64', story='A relative\'s PC crashed while she was doing several things at once. Recover her important files and work out what she was doing.',
  extra=[('1.F1', 'flag3.png extracted from Important.rar (Figure 1.13)', 'work/lab1/flag3.png'),
         ('1.F2', 'First render attempt - misaligned (Figure 1.17)', 'work/lab1/mspaint_try1.png'),
         ('1.F3', 'mspaint canvas rendered from raw process memory, aligned and flipped (Figure 1.18)', 'work/lab1/mspaint_canvas.png')],
  reasoning='''
<p><b>Flag 1 - why <code>consoles</code> and not just <code>cmdscan</code>.</b> <code>cmdscan</code> only shows the commands a user typed. Here that was <code>St4G3$1</code>, which is just the name of a program. The flag was what that program printed on the screen. <code>consoles</code> shows the whole text that was still on the command window, including the output. The window was still open when the memory was captured, so the text was still in memory, and that is where I found the base64 string.</p>
<p><b>Flag 3 (Important.rar) - <code>filescan</code>, <code>dumpfiles</code> and <code>hashdump</code>.</b> <code>filescan</code> searches memory for file records, so it can find a file that a program had open. <code>dumpfiles</code> then copies that file out of the part of memory where Windows keeps recently used files. That gave me the RAR archive. The archive said its password was Alissa's NTLM hash. <code>hashdump</code> reads the Windows password store (the SAM and SYSTEM registry hives) from memory and prints each user's hash. I did not need to crack anything, because the hash itself was the password.</p>
<p><b>Flag 2 (Paint drawing) - <code>memdump</code>.</b> The drawing was never saved as a file, so <code>filescan</code> and <code>dumpfiles</code> could not find it. Searching for text with <code>strings</code> also failed, because a drawing is made of pixels, not letters. <code>memdump</code> saves all the memory used by the Paint program, and that includes the picture being drawn. When I displayed those bytes as an image 615 pixels wide and flipped it upside down (Windows stores bitmaps bottom row first), the handwritten flag appeared. This is the same as opening the dump in GIMP as "Raw image data".</p>
''',
  extra_sections=''),
2: dict(name='A New World', prof='Win7SP1x64', story='A Windows 7 image with an active password manager (KeePass) and browser (Chrome) session. Three flags; one needs a flag from Lab 1.',
  extra=[('2.F1', 'Password.png recovered with dumpfiles - the master password is in the bottom-right corner (Figure 2.10)', 'work/lab2/Password.png'),
         ('2.F2', 'Important.png extracted from the MEGA zip (Figure 2.16)', 'work/lab2/Important.png')],
  reasoning='''
<p><b>Flag 1 - <code>envars</code>.</b> Every Windows program gets its own copy of the system settings called environment variables. <code>envars</code> prints these for each program. One variable, <code>NEW_TMP</code>, looked like a folder path, but the part after <code>C:&#92;Windows&#92;</code> was really a base64 string. It appeared in every program, which shows it was set for the whole system. Decoding it gave the flag.</p>
<p><b>Flag 2 - the KeePass database.</b> <code>cmdline</code> showed that KeePass had been opened with <code>Hidden.kdbx</code>. <code>filescan</code> found where that file was in memory and <code>dumpfiles</code> copied it out. <code>hashdump</code> did not help here, because the KeePass master password is not the same as a Windows login password. The master password was written on another file in memory, <code>Password.png</code>. Inside the database the flag was in the <b>Recycle Bin</b> folder. KeePass does not delete entries straight away; it moves them to the Recycle Bin, so "deleted" data is still there.</p>
<p><b>Flag 3 - how I made the zip password.</b> The community plugin <code>chromehistory</code> shows the websites visited in Chrome. One of them was a MEGA link, and from it I downloaded <code>Important.zip</code>. The zip's note said: <i>"Password is SHA1(stage-3-FLAG) from Lab-1. Password is in lowercase."</i> So I took the Lab 1 stage-3 flag exactly as it is, <code>flag{w3ll_3rd_stage_was_easy}</code>, with no extra newline (<code>echo -n</code>). I hashed it with <b>SHA-1</b> and used the result in <b>lowercase</b>: <code>6045dd90029719a039fd2d2ebcca718439dd100a</code>. That opened the zip.</p>
''',
  extra_sections=''),
3: dict(name='The Evil\'s Den', prof='Win7SP1x86_23418', story='A malicious script encrypted a secret. One flag split into two halves; the first half unlocks the second. Note-2 says the first half is the key to the second.',
  extra=[],
  reasoning='''
<p><b>What evilscript.py does (Figure 3.7).</b> The script takes a secret message. For each character it does an XOR with the number 3 (<code>ord(c) ^ 3</code>), which changes each letter into a different one. Then it encodes the result in base64 and saves it to <code>vip.txt</code>. In short: <code>vip.txt = base64( secret XOR 3 )</code>.</p>
<p><b>How I reversed it (Figure 3.9, <code>tools/reverse_evilscript.py</code>).</b> I did the steps backwards. First I base64-decoded <code>am1gd2V4M20wXGs3b2U=</code>. Then I did XOR 3 again on every byte. Doing XOR with the same number twice gives back the original, because <code>(c ^ 3) ^ 3 = c</code>. The result was <code>inctf{0n3_h4lf</code>. For example, <code>'j'</code> is 0x6a, and 0x6a XOR 3 = 0x69, which is <code>'i'</code>.</p>
<p><b>The second half.</b> I started with <code>cmdline</code> because it shows how each program was opened. Notepad's command line includes the file it opened, so it led straight to the script and its output. Then <code>filescan</code> for picture files on the Desktop found <code>suspision1.jpeg</code>, which stood out because of its odd name. The lab's Note-2 says the first half is needed for the second half, so I used <code>inctf{0n3_h4lf</code> as the steghide password. It gave me <code>_1s_n0t_3n0ugh}</code>.</p>
''',
  extra_sections=''),
4: dict(name='Obsession', prof='Win7SP1x64', story='Several desktop files, at least one deleted. One flag.',
  extra=[],
  reasoning='''
<p><b>The image dead end.</b> <code>galf.jpeg</code> is "flag" spelled backwards, so I checked it first with exiftool and steghide. It only said "Move on bro, there is nothing here :)". I still wrote it in my log. Recording a dead end shows that I checked the obvious lead and ruled it out, so another investigator does not have to repeat it, and my record of what I did stays complete.</p>
<p><b>Why <code>dumpfiles</code> failed but <code>mftparser</code> worked.</b> <code>filescan</code> still listed <code>Important.txt</code>, because the file's record was still in memory. But <code>dumpfiles</code> does not read the hard disk. It can only copy a file's contents if Windows still has them cached in memory. Here <code>dumpfiles</code> found the file's record (Figure 4.6) but saved nothing, because the file had been deleted and its contents were no longer in memory. So a file appearing in a list does not mean its contents can be recovered. <code>mftparser</code> works differently. It looks for the NTFS Master File Table (MFT) entries in memory. Each MFT entry is a small record about one file. When a file is very small (under about 700 bytes), NTFS stores its contents <b>inside</b> the MFT entry itself. This is called a <b>resident</b> file. Important.txt was small enough, so its full text was inside the MFT entry, even after the file was deleted. The text had extra line breaks between the characters, and after removing them I had the flag.</p>
''',
  extra_sections=''),
5: dict(name='Black Tuesday', prof='Win7SP1x64', story='An archive manager was in use. Two flags; the first unlocks the second.',
  extra=[('5.F1', 'Stage2.png extracted from SW1wb3J0YW50.rar with the stage-1 flag (Figure 5.11)', 'work/lab5/Stage2.png')],
  reasoning='''
<p><b>Browser history plugin.</b> I used the built-in <code>iehistory</code> plugin because this computer used Internet Explorer, not Chrome. <code>chromehistory</code> found nothing (Figure 5.7). <code>iehistory</code> reads Internet Explorer's history records, which also list files opened through Windows Explorer, so they showed the pictures the user had opened.</p>
<p><b>Reasoning.</b> The process list did not show anything suspicious, so I looked at the browser history next. It listed two <code>.bmp</code> files with very long, random-looking names. They were base64, and decoding them gave two almost identical flags, one for "L4B_3" and one for "L4B_5". The L4B_3 one did not open the archive (it was a trap). The L4B_5 one did. The archive's own name, <code>SW1wb3J0YW50</code>, is also base64 for "Important".</p>
''',
  extra_sections=''),
}

def build():
    css = open(os.path.join(ROOT, 'tools', 'report.css')).read()
    hashes = [l.split() for l in open(os.path.join(ROOT, 'evidence', 'image_hashes.txt')) if l.strip()]
    h = []
    h.append(f'<!doctype html><html><head><meta charset="utf-8"><title>SWS405 Assignment 2 - MemLabs Report</title><style>{css}</style></head><body>')
    h.append('''<section class="cover">
<div class="inst">Royal University of Bhutan<br>College of Science and Technology, Rinchending<br>Software Engineering Programme</div>
<h1>SWS405 Digital Forensics<br><span>Assignment 2 - MemLabs Memory Forensics (Labs 1-5)</span></h1>
<table class="meta">
<tr><th>Student name</th><td>Tandin Wangchuk</td></tr>
<tr><th>Student number</th><td>02230304</td></tr>
<tr><th>Module tutor</th><td>Pema Thinley</td></tr>
<tr><th>Semester</th><td>Autumn 2026</td></tr>
<tr><th>Date</th><td>8 December 2026</td></tr>
</table></section>''')
    # summary
    h.append('<h2>1. Summary of flags</h2><table class="flags"><tr><th>Lab</th><th>Flag</th><th>Value</th><th>Main technique</th><th>Evidence</th></tr>')
    for lab, which, val, tech, fig in FLAGS:
        h.append(f'<tr><td>{lab}</td><td>{E(which)}</td><td><code class="flag">{E(val)}</code></td><td>{E(tech)}</td><td>Fig. {fig}</td></tr>')
    h.append('</table><p>All ten flags for the five compulsory labs were recovered. Lab 6 (optional bonus) was not attempted.</p>')
    # setup
    h.append('''<h2>2. Environment and method</h2>
<ul>
<li><b>Platform:</b> Kali Linux (x86_64). <b>Volatility 2.6.1</b> (Python 2) run through a small wrapper (<code>~/.local/bin/volatility</code>) that executes <code>vol.py</code> in a Docker container (<code>memlabs-vol2</code>). The <code>apt</code> package is not available on current Kali, so this is the Option B install packaged in a container. The same wrapper approach provides <code>unrar</code>, <code>steghide</code> and <code>strings</code>.</li>
<li><b>Community plugins:</b> <code>github.com/superponible/volatility-plugins</code> cloned to <code>~/volatility-plugins</code> and loaded with <code>--plugins=</code> for <code>chromehistory</code>.</li>
<li><b>Other tools:</b> keepassxc-cli, 7-Zip, unzip, exiftool, sha1sum, base64, Python 3 (Pillow, NumPy) for my own helper scripts in <code>tools/</code>.</li>
<li><b>Lab images:</b> downloaded from the MemLabs GitHub README links (MEGA) and extracted with 7-Zip. Hashes were recorded before analysis (Table 1).</li>
<li><b>Workflow:</b> for every lab I followed the Part B checklist: imageinfo &rarr; pslist/pstree &rarr; cmdscan/consoles &rarr; envars &rarr; filescan/dumpfiles &rarr; hashdump &rarr; mftparser &rarr; browser history. I skipped steps only when they clearly didn't apply, and I logged dead ends.</li>
<li><b>Evidence capture:</b> every command was run through <code>tools/evidence.py</code>. It runs the exact command shown, saves the complete output with start time, duration and exit code to <code>evidence/labN/NN.txt</code>, and renders a labelled terminal image of that output to <code>screenshots/labN/NN.png</code>. Matching lines are highlighted. Very long outputs (e.g. pslist, mftparser) are shortened in the image, with a note pointing to the full text file.</li>
</ul>
<table class="hash"><caption>Table 1 - Memory images analysed</caption><tr><th>Image</th><th>Size (bytes)</th><th>MD5</th><th>SHA-256</th></tr>''')
    for md5, sha, size, name in hashes:
        h.append(f'<tr><td>{name}</td><td>{int(size):,}</td><td><code>{md5}</code></td><td><code class="sm">{sha}</code></td></tr>')
    h.append('</table>')
    # labs
    for lab in range(1, 6):
        L = LABS[lab]; lg = log(lab)
        h.append(f'<h2 class="lab">{lab + 2}. Lab {lab} - {E(L["name"])}</h2>')
        h.append(f'<p class="story"><b>Scenario:</b> {E(L["story"])} <b>Profile used:</b> <code>{L["prof"]}</code></p>')
        h.append('<h3>Flags</h3><ul class="fl">')
        for f in FLAGS:
            if f[0] == lab:
                h.append(f'<li>{E(f[1])}: <code class="flag">{E(f[2])}</code> &nbsp;<span class="ref">(Fig. {f[4]})</span></li>')
        h.append('</ul>')
        h.append('<h3>Investigation log</h3><table class="log"><tr><th>#</th><th>Time</th><th>Command</th><th>What it showed</th></tr>')
        for sid in sorted(lg):
            e = lg[sid]; t = e['started'].split('T')[1]
            note = NOTES[lab].get(sid, '')
            cls = ' class="dead"' if 'dead end' in (e['title'] + note).lower() else (' class="win"' if 'FLAG' in note else '')
            h.append(f'<tr{cls}><td>{lab}.{int(sid)}</td><td>{t}</td><td><code>{E(e["cmd"])}</code></td><td>{E(note)}</td></tr>')
        h.append('</table><p class="legend"><span class="win-k"></span> produced a flag &nbsp; <span class="dead-k"></span> dead end (documented)</p>')
        h.append('<h3>Forensic reasoning</h3>' + L['reasoning'])
        h.append('<h3>Evidence (screenshots)</h3>')
        for sid in sorted(lg):
            h.append(f'<figure><img src="screenshots/lab{lab}/{sid}.png"><figcaption>Figure {lab}.{int(sid)} - {E(lg[sid]["title"])}. Full output: <code>evidence/lab{lab}/{sid}.txt</code></figcaption></figure>')
        for fid, cap, path in L['extra']:
            h.append(f'<figure class="art"><img src="{path}"><figcaption>Figure {fid} - {cap}</figcaption></figure>')
    h.append('''<h2>8. Lab 6 (optional bonus)</h2><p>Not attempted.</p>
<h2>9. Deliverables in this folder</h2>
<ul><li><code>Report.pdf</code> / <code>Report.html</code> - this report.</li>
<li><code>Investigation_Log.md</code> - every command in the order it was run, with timestamps.</li>
<li><code>evidence/labN/NN.txt</code> - complete raw output of each command; <code>evidence/image_hashes.txt</code>.</li>
<li><code>screenshots/labN/NN.png</code> - labelled screenshots referenced as Figure N.NN.</li>
<li><code>work/labN/</code> - extracted artifacts (archives, images, KeePass DB, dumps).</li>
<li><code>tools/</code> - my helper scripts (evidence runner, evilscript reverser, MFT data decoder, canvas finder/renderer).</li></ul>
</body></html>''')
    open(os.path.join(ROOT, 'Report.html'), 'w').write('\n'.join(h))
    # markdown log
    m = ['# SWS405 Assignment 2 - Investigation Log (MemLabs Labs 1-5)', '',
         'Every command below was run in `work/labN/` (memory image symlinked there). Full outputs: `evidence/labN/<step>.txt`.', '']
    for lab in range(1, 6):
        lg = log(lab); m += [f'## Lab {lab} - {LABS[lab]["name"]}  (profile `{LABS[lab]["prof"]}`)', '']
        for sid in sorted(lg):
            e = lg[sid]
            m += [f'**{lab}.{int(sid)} - {e["title"]}**  ({e["started"].replace("T", " ")}, {e["secs"]}s, exit {e["rc"]})', '',
                  '```bash', e['cmd'], '```', f'> {NOTES[lab].get(sid, "")}', '']
    open(os.path.join(ROOT, 'Investigation_Log.md'), 'w').write('\n'.join(m))


import re as _re
def h2m(t):
    t = t.strip()
    t = _re.sub(r'</p>\s*<p>', '\n\n', t)
    t = _re.sub(r'</?p>', '', t)
    t = _re.sub(r'</?b>', '**', t); t = _re.sub(r'</?i>', '*', t)
    t = _re.sub(r'<code[^>]*>(.*?)</code>', r'`\1`', t)
    t = _re.sub(r'<[^>]+>', '', t)
    return html.unescape(t).replace('\\\\', '\\')

def build_md():
    hashes = [l.split() for l in open(os.path.join(ROOT, 'evidence', 'image_hashes.txt')) if l.strip()]
    m = ['# SWS405 Digital Forensics - Assignment 2', '## MemLabs Memory Forensics (Labs 1-5)', '',
         '| | |', '|---|---|', '| **Student name** | Tandin Wangchuk |', '| **Student number** | 02230304 |',
         '| **Module tutor** | Pema Thinley |', '| **Programme** | Software Engineering, College of Science and Technology, RUB |',
         '| **Semester** | Autumn 2026 |', '| **Date** | 8 December 2026 |', '',
         '## 1. Summary of flags', '', '| Lab | Flag | Value | Main technique | Evidence |', '|---|---|---|---|---|']
    for lab, which, val, tech, fig in FLAGS:
        m.append(f'| {lab} | {which} | `{val}` | {tech} | Fig. {fig} |')
    m += ['', 'All ten flags for the five compulsory labs were recovered. Lab 6 (optional bonus) was not attempted.', '',
          '## 2. Environment and method', '',
          '- **Platform:** Kali Linux (x86_64). **Volatility 2.6.1** (Python 2) run through a wrapper (`~/.local/bin/volatility`) that executes `vol.py` in a Docker container (`memlabs-vol2`), because the `apt` package is not available on current Kali (Option B, containerised). `unrar`, `steghide` and `strings` are provided the same way.',
          '- **Community plugins:** `github.com/superponible/volatility-plugins` cloned to `~/volatility-plugins` and loaded with `--plugins=` for `chromehistory`.',
          '- **Other tools:** keepassxc-cli, 7-Zip, unzip, exiftool, sha1sum, base64, Python 3 (Pillow, NumPy) for my helper scripts in `tools/`.',
          '- **Lab images:** downloaded from the MemLabs GitHub README links (MEGA) and extracted with 7-Zip. Hashes were recorded before analysis (Table 1).',
          '- **Workflow:** for every lab I followed the Part B checklist: imageinfo -> pslist/pstree -> cmdscan/consoles -> envars -> filescan/dumpfiles -> hashdump -> mftparser -> browser history. I skipped steps only when they clearly did not apply, and I logged dead ends.',
          '- **Evidence capture:** every command was run through `tools/evidence.py`. It runs the exact command shown, saves the complete output with start time, duration and exit code to `evidence/labN/NN.txt`, and renders a labelled terminal image of that output to `screenshots/labN/NN.png`. Matching lines are highlighted; very long outputs are shortened in the image, with a note pointing to the full text file.',
          '', '**Table 1 - Memory images analysed**', '', '| Image | Size (bytes) | MD5 | SHA-256 |', '|---|---|---|---|']
    for md5, sha, size, name in hashes:
        m.append(f'| {name} | {int(size):,} | `{md5}` | `{sha}` |')
    for lab in range(1, 6):
        L = LABS[lab]; lg = log(lab)
        m += ['', f'## {lab + 2}. Lab {lab} - {L["name"]}', '', f'> **Scenario:** {L["story"]} **Profile used:** `{L["prof"]}`', '', '### Flags', '']
        for f in FLAGS:
            if f[0] == lab: m.append(f'- {f[1]}: `{f[2]}` (Fig. {f[4]})')
        m += ['', '### Investigation log', '', '| # | Time | Command | What it showed |', '|---|---|---|---|']
        for sid in sorted(lg):
            e = lg[sid]; note = NOTES[lab].get(sid, '')
            tag = ' **[FLAG]**' if 'FLAG' in note else (' *[dead end]*' if 'dead end' in (e['title'] + note).lower() else '')
            cmd = e['cmd'].replace('|', '\\|')
            m.append(f'| {lab}.{int(sid)} | {e["started"].split("T")[1]} | `{cmd}` | {note.replace("|", "/")}{tag} |')
        m += ['', '### Forensic reasoning', '', h2m(L['reasoning']), '', '### Evidence (screenshots)', '']
        for sid in sorted(lg):
            m += [f'**Figure {lab}.{int(sid)} - {lg[sid]["title"]}** (full output: `evidence/lab{lab}/{sid}.txt`)', '',
                  f'![Figure {lab}.{int(sid)}](screenshots/lab{lab}/{sid}.png)', '']
        for fid, cap, path in L['extra']:
            m += [f'**Figure {fid} - {h2m(cap)}**', '', f'![Figure {fid}]({path})', '']
    m += ['## 8. Lab 6 (optional bonus)', '', 'Not attempted.', '', '## 9. Files submitted', '',
          '- `Report.md` - this report', '- `Investigation_Log.md` - every command in the order it was run, with timestamps',
          '- `evidence/labN/NN.txt` - complete raw output of each command; `evidence/image_hashes.txt`',
          '- `screenshots/labN/NN.png` - labelled screenshots referenced as Figure N.NN',
          '- `work/labN/` - extracted artifacts (archives, images, KeePass DB)',
          '- `tools/` - my helper scripts (evidence runner, evilscript reverser, MFT data decoder, canvas finder/renderer)', '']
    open(os.path.join(ROOT, 'Report.md'), 'w').write('\n'.join(m).replace('`jm`wex3m0\\k7oe`', '`` jm`wex3m0\\k7oe ``'))

if __name__ == '__main__':
    build(); build_md(); print('Report.html, Report.md and Investigation_Log.md written')
