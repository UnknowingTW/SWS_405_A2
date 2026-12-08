#!/usr/bin/env python3
"""
evidence.py  -  runs the investigation commands for each MemLabs lab, saves the
full output of every command to evidence/labN/, and renders a labelled terminal
screenshot of the real output to screenshots/labN/.

usage:  python3 tools/evidence.py 1 2 3        # run labs 1,2,3
        python3 tools/evidence.py --render 1   # re-render screenshots from saved output
"""
import json, os, re, subprocess, sys, time, datetime, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HOME = os.path.expanduser('~')
VP = '--plugins=$HOME/volatility-plugins'

def vol(lab, prof, args, plugins=False):
    p = f'{VP} ' if plugins else ''
    return f'volatility {p}-f MemoryDump_Lab{lab}.raw --profile={prof} {args}'

# --------------------------------------------------------------------------
# Step definitions:  (id, title, command, highlight-regex or None)
# --------------------------------------------------------------------------
P1, P2, P3, P4, P5 = 'Win7SP1x64', 'Win7SP1x64', 'Win7SP1x86_23418', 'Win7SP1x64', 'Win7SP1x64'

STEPS = {
1: [
 ('01', 'imageinfo - identify the OS profile', 'volatility -f MemoryDump_Lab1.raw imageinfo', r'Suggested Profile'),
 ('02', 'pslist - running processes', vol(1, P1, 'pslist'), r'cmd\.exe|mspaint|WinRAR|DumpIt'),
 ('03', 'pstree - parent/child relationships', vol(1, P1, 'pstree'), r'cmd\.exe|mspaint|WinRAR|DumpIt|explorer'),
 ('04', 'cmdscan - command history buffers', vol(1, P1, 'cmdscan'), r'St4G3'),
 ('05', 'consoles - full console screen buffer', vol(1, P1, 'consoles'), r'ZmxhZ3'),
 ('06', 'Decode the base64 string -> FLAG 1', 'echo ZmxhZ3t0aDFzXzFzX3RoM18xc3Rfc3Q0ZzMhIX0= | base64 -d; echo', r'flag\{'),
 ('07', 'envars - variable names ranked by rarity (dead end)', vol(1, P1, 'envars') + " > envars.txt; awk 'NR>2 {print $4}' envars.txt | sort | uniq -c | sort -n | head -30", None),
 ('08', 'cmdline - what WinRAR had open', vol(1, P1, 'cmdline -p 1512'), r'Important\.rar'),
 ('09', 'filescan - locate Important.rar', vol(1, P1, 'filescan') + ' > filescan.txt; grep -i important filescan.txt', r'Important\.rar'),
 ('10', 'dumpfiles - extract Important.rar from memory', 'mkdir -p rar && ' + vol(1, P1, 'dumpfiles -Q 0x000000003fa3ebc0 -D rar/') + ' && cp rar/file.None.*.dat Important.rar && file Important.rar', r'RAR archive'),
 ('11', 'Try to open the archive (no password)', 'unrar x -p- -y Important.rar', r'(?i)password|NTLM'),
 ('12', 'hashdump - recover account NTLM hashes', vol(1, P1, 'hashdump'), r'Alissa'),
 ('13', 'Unlock Important.rar with UPPERCASE NTLM hash -> FLAG 2', "unrar x -y -pF4FF64C8BAAC57D22F22EDC681055BA6 Important.rar && file flag3.png", r'All OK|flag3\.png'),
 ('14', 'memdump - dump the mspaint.exe process memory', vol(1, P1, 'memdump -p 2424 -D .') + ' && ls -l 2424.dmp', r'2424\.dmp'),
 ('15', 'strings search of mspaint memory for a flag (dead end)', "strings -a 2424.dmp | grep -iE 'flag\\{|inctf\\{' | head; echo \"[matches: $(strings -a 2424.dmp | grep -ciE 'flag\\{|inctf\\{')]\"", r'matches'),
 ('16', 'Search mspaint memory for a raw bitmap canvas', 'python3 ../../tools/find_canvas.py 2424.dmp', r'width=\s*615'),
 ('17', 'First render attempt at the first candidate block (wrapped/misaligned)', 'python3 ../../tools/render_canvas.py 2424.dmp 0x5d0000 615 700 mspaint_try1.png', r'rendered'),
 ('18', 'Re-render aligned to a row start (x-offset 150 px, 480 rows in) -> FLAG 3', 'python3 ../../tools/render_canvas.py 2424.dmp 0x6c06d8 615 300 mspaint_canvas.png', r'rendered'),
],
2: [
 ('01', 'imageinfo - identify the OS profile', 'volatility -f MemoryDump_Lab2.raw imageinfo', r'Suggested Profile'),
 ('02', 'pslist - running processes', vol(2, P2, 'pslist'), r'chrome|KeePass|notepad'),
 ('03', 'cmdscan / consoles - terminal activity (dead end)', vol(2, P2, 'cmdscan') + ' ; ' + vol(2, P2, 'consoles'), None),
 ('04', 'envars - custom NEW_TMP variable', vol(2, P2, 'envars') + ' | grep -i NEW_TMP | head -8', r'NEW_TMP'),
 ('05', 'Decode NEW_TMP value -> FLAG 1', 'echo ZmxhZ3t3M2xjMG0zX1QwXyRUNGczXyFfT2ZfTDRCXzJ9 | base64 -d; echo', r'flag\{'),
 ('06', 'cmdline - KeePass opened Hidden.kdbx', vol(2, P2, 'cmdline -p 3008,3260'), r'kdbx|\.txt'),
 ('07', 'filescan - database and password image', vol(2, P2, 'filescan') + " > filescan.txt; grep -iE 'kdbx|password' filescan.txt", r'Hidden\.kdbx|Password\.png'),
 ('08', 'dumpfiles - extract Hidden.kdbx', 'mkdir -p kdbx && ' + vol(2, P2, 'dumpfiles -Q 0x000000003fb112a0 -D kdbx/') + ' && cp kdbx/file.None.*.dat Hidden.kdbx && file Hidden.kdbx', r'Keepass'),
 ('09', 'hashdump - account hashes (not the KeePass master password)', vol(2, P2, 'hashdump'), None),
 ('10', 'dumpfiles - extract Password.png', 'mkdir -p png && ' + vol(2, P2, 'dumpfiles -Q 0x000000003fce1c70 -D png/') + ' && cp png/file.None.*.dat Password.png && file Password.png', r'PNG image'),
 ('11', 'Open Hidden.kdbx with master password P4SSw0rd_123', "echo 'P4SSw0rd_123' | keepassxc-cli ls -R Hidden.kdbx", r'Recycle Bin|Sabka Baap'),
 ('12', 'Recycle Bin entry "Sabka Baap" -> FLAG 2', "echo 'P4SSw0rd_123' | keepassxc-cli show -s Hidden.kdbx 'Recycle Bin/Sabka Baap'", r'flag\{'),
 ('13', 'chromehistory (community plugin) - visited URLs', vol(2, P2, 'chromehistory', plugins=True) + ' > chromehistory.txt; head -4 chromehistory.txt; grep -iE "mega|drive" chromehistory.txt', r'mega\.nz'),
 ('14', 'Downloaded MEGA file - read the zip comment', 'ls -l Important.zip; unzip -z Important.zip', r'SHA1|lowercase'),
 ('15', 'Derive password: SHA1 of Lab 1 stage-3 flag (lowercase hex)', "echo -n 'flag{w3ll_3rd_stage_was_easy}' | sha1sum", r'6045dd'),
 ('16', 'Unzip Important.zip -> FLAG 3', '7z x -y -p6045dd90029719a039fd2d2ebcca718439dd100a Important.zip && file Important.png', r'Everything is Ok|PNG'),
],
3: [
 ('01', 'imageinfo - identify the OS profile (32-bit)', 'volatility -f MemoryDump_Lab3.raw imageinfo', r'Suggested Profile'),
 ('02', 'pslist - running processes', vol(3, P3, 'pslist'), r'notepad'),
 ('03', 'cmdscan / consoles (dead end)', vol(3, P3, 'cmdscan') + ' ; ' + vol(3, P3, 'consoles'), None),
 ('04', 'cmdline - files opened in notepad', vol(3, P3, 'cmdline') + ' | grep -iA1 notepad', r'evilscript|vip\.txt'),
 ('05', 'filescan - locate script, output and images', vol(3, P3, 'filescan') + " > filescan.txt; grep -iE 'evilscript|vip\\.txt|\\.jpe?g' filescan.txt | grep -viE 'Windows\\\\|Python27|Program Files'", r'evilscript\.py\.py|vip\.txt|suspision1\.jpeg'),
 ('06', 'dumpfiles - extract evilscript.py and vip.txt', 'mkdir -p d && ' + vol(3, P3, 'dumpfiles -Q 0x000000003de1b5f0,0x000000003e727e50 -D d/ -n') + ' && ls d/', r'evilscript|vip'),
 ('07', 'Read the malicious script', "tr -d '\\000' < d/*evilscript.py.py*", r'\^3|base64'),
 ('08', 'Read its output (vip.txt)', "tr -d '\\000' < d/*vip.txt*; echo", r'am1g'),
 ('09', 'Reverse the transformation -> first half', 'python3 ../../tools/reverse_evilscript.py d/*vip.txt*', r'inctf'),
 ('10', 'dumpfiles - extract the out-of-place image suspision1.jpeg', 'mkdir -p j && ' + vol(3, P3, 'dumpfiles -Q 0x0000000004f34148 -D j/') + ' && cp j/file.None.*.dat suspision1.jpeg && file suspision1.jpeg', r'JPEG'),
 ('11', 'steghide with first half as passphrase -> second half', "steghide extract -sf suspision1.jpeg -p 'inctf{0n3_h4lf' -xf secret.txt -f && cat secret.txt; echo", r'wrote|_1s_'),
 ('12', 'Join the two halves -> FLAG', "echo \"inctf{0n3_h4lf$(cat secret.txt)\"", r'inctf'),
],
4: [
 ('01', 'imageinfo - identify the OS profile', 'volatility -f MemoryDump_Lab4.raw imageinfo', r'Suggested Profile'),
 ('02', 'pslist - running processes', vol(4, P4, 'pslist'), r'StikyNot|explorer'),
 ('03', 'filescan - files on users\' Desktops', vol(4, P4, 'filescan') + " > filescan.txt; grep -i 'Desktop\\\\' filescan.txt | grep -v desktop.ini", r'Important\.txt|galf|Screenshot1'),
 ('04', 'dumpfiles - extract galf.jpeg (suspicious image)', 'mkdir -p g && ' + vol(4, P4, 'dumpfiles -Q 0x000000003e8ad250 -D g/') + ' && cp g/file.None.*.dat galf.jpeg && file galf.jpeg', r'JPEG'),
 ('05', 'Steganography check on galf.jpeg (dead end)', "exiftool galf.jpeg | grep -iE 'comment|size|type'; steghide extract -sf galf.jpeg -p '' -xf galf_hidden.txt -f; cat galf_hidden.txt; echo", r'(?i)nothing|move on'),
 ('06', 'dumpfiles - try to extract Important.txt (fails)', 'mkdir -p t && ' + vol(4, P4, 'dumpfiles -Q 0x000000003fc398d0 -D t/') + '; echo "--- files written:"; ls -l t/', r'files written|total 0'),
 ('07', 'mftparser - parse resident MFT records', vol(4, P4, 'mftparser') + ' > mftparser.txt; grep -n "Important.txt" mftparser.txt', r'Important\.txt'),
 ('08', 'MFT record for Important.txt with resident $DATA', "grep -B22 -A20 'SlimShady.Desktop.Important.txt$' mftparser.txt | sed -n '/MFT entry found/,$p'", r'^\d{10}:'),
 ('09', 'Rebuild $DATA and strip CR/LF -> FLAG', 'python3 ../../tools/mft_data.py mftparser.txt Important.txt', r'inctf'),
],
5: [
 ('01', 'imageinfo - identify the OS profile', 'volatility -f MemoryDump_Lab5.raw imageinfo', r'Suggested Profile'),
 ('02', 'pslist - running processes', vol(5, P5, 'pslist'), r'WinRAR|iexplore|NOTEPAD|notepad'),
 ('03', 'cmdline - what WinRAR had open', vol(5, P5, 'cmdline -p 2924'), r'\.rar'),
 ('04', 'filescan - locate the archive', vol(5, P5, 'filescan') + " > filescan.txt; grep -iE '\\.rar' filescan.txt", r'SW1wb3J0YW50'),
 ('05', 'dumpfiles - extract SW1wb3J0YW50.rar', 'mkdir -p r && ' + vol(5, P5, 'dumpfiles -Q 0x000000003eed56f0 -D r/') + ' && cp r/file.None.*.dat SW1wb3J0YW50.rar && file SW1wb3J0YW50.rar; echo -n SW1wb3J0YW50 | base64 -d; echo', r'RAR|Important'),
 ('06', 'Try to open the archive (password required)', 'unrar x -p- -y SW1wb3J0YW50.rar', r'(?i)password|incorrect|encrypted|Stage2'),
 ('07', 'chromehistory - wrong browser for this image (dead end)', vol(5, P5, 'chromehistory', plugins=True) + ' 2>&1 | tail -5', None),
 ('08', 'iehistory - Internet Explorer / WinINet history', vol(5, P5, 'iehistory') + ' > iehistory.txt; grep -iE "Location" iehistory.txt | grep -iE "\\.bmp|\\.rar" | sort -u', r'ZmxhZ3'),
 ('09', 'Decode the long base64 filenames -> FLAG 1', 'for s in ZmxhZ3shIV93M0xMX2QwbjNfU3Q0ZzMtMV8wZl9MNEJfM19EMG4zXyEhfQ ZmxhZ3shIV93M0xMX2QwbjNfU3Q0ZzMtMV8wZl9MNEJfNV9EMG4zXyEhfQ; do echo "$s==" | base64 -d 2>/dev/null; echo; done', r'L4B_5'),
 ('10', 'Wrong (Lab 3) variant as password (dead end)', "unrar x -y -p'flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_3_D0n3_!!}' SW1wb3J0YW50.rar", r'(?i)incorrect|wrong|corrupt|password'),
 ('11', 'Correct Lab 5 flag as password -> FLAG 2', "unrar x -y -p'flag{!!_w3LL_d0n3_St4g3-1_0f_L4B_5_D0n3_!!}' SW1wb3J0YW50.rar && file Stage2.png", r'All OK|Stage2\.png'),
],
}

# --------------------------------------------------------------------------
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
COLS, MAXLINES, FS = 150, 55, 14

def render(lab, sid, title, cmd, out, rc, started, hl, png):
    f = ImageFont.truetype(FONT, FS); fb = ImageFont.truetype(FONTB, FS); fc = ImageFont.truetype(SANS, 16)
    lh = FS + 5; cw = f.getlength('M')
    cwd = f'~/Desktop/TW-assignments/Assignment_2/work/lab{lab}'
    rows = []  # (text, kind)
    rows.append((f'┌──(kp@kali)-[{cwd}]', 'prompt'))
    for i, part in enumerate(textwrap.wrap(cmd, COLS - 4, break_long_words=True, break_on_hyphens=False) or ['']):
        rows.append((('└─$ ' if i == 0 else '    ') + part, 'cmd'))
    lines = out.rstrip('\n').split('\n') if out.strip() else ['(no output)']
    wrapped = []
    for l in lines:
        l = l.replace('\t', '    ').rstrip()
        chunks = [l[i:i + COLS] for i in range(0, max(len(l), 1), COLS)] or ['']
        for c in chunks:
            wrapped.append((c, 'hl' if hl and re.search(hl, l) else 'out'))
    if len(wrapped) > MAXLINES:
        keep = [i for i, (_, k) in enumerate(wrapped) if k == 'hl']
        # show head of output plus every highlighted line (with a little context)
        sel = set(range(0, 18))
        for i in keep:
            sel.update(range(max(0, i - 2), min(len(wrapped), i + 3)))
        sel = sorted(sel)
        if len(sel) > MAXLINES: sel = sel[:MAXLINES]
        out_rows, prev = [], -1
        for i in sel:
            if i != prev + 1:
                out_rows.append((f'   [... {i - prev - 1} lines omitted in screenshot - full output in evidence/lab{lab}/{sid}.txt ...]', 'note'))
            out_rows.append(wrapped[i]); prev = i
        if prev < len(wrapped) - 1:
            out_rows.append((f'   [... {len(wrapped) - 1 - prev} more lines - full output in evidence/lab{lab}/{sid}.txt ...]', 'note'))
        wrapped = out_rows
    rows += wrapped
    rows.append((f'┌──(kp@kali)-[{cwd}]', 'prompt')); rows.append(('└─$ ▌', 'cmd'))
    W = int(40 + cw * COLS); capH = 44; barH = 30
    H = capH + barH + 16 + lh * len(rows) + 16
    img = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    d.text((14, 12), f'Figure {lab}.{int(sid)}  -  Lab {lab}: {title}', font=fc, fill=(20, 20, 20))
    d.rectangle([0, capH, W, H], fill=(18, 20, 26))
    d.rectangle([0, capH, W, capH + barH], fill=(48, 52, 62))
    for k, c in enumerate([(255, 95, 87), (255, 189, 46), (40, 200, 64)]):
        d.ellipse([12 + k * 20, capH + 9, 24 + k * 20, capH + 21], fill=c)
    ts = started.strftime('%Y-%m-%d %H:%M:%S')
    d.text((84, capH + 7), f'kp@kali: {cwd}   |   captured by tools/evidence.py   |   run {ts}   exit={rc}', font=f, fill=(200, 200, 205))
    y = capH + barH + 12
    for text, kind in rows:
        if kind == 'prompt':
            d.text((16, y), text, font=fb, fill=(80, 160, 255))
        elif kind == 'cmd':
            d.text((16, y), text[:4], font=fb, fill=(80, 160, 255)); d.text((16 + cw * 4, y), text[4:], font=fb, fill=(240, 240, 240))
        elif kind == 'hl':
            d.rectangle([12, y - 1, 20 + cw * min(len(text), COLS), y + lh - 3], fill=(92, 78, 0))
            d.text((16, y), text, font=fb, fill=(255, 236, 120))
        elif kind == 'note':
            d.text((16, y), text, font=f, fill=(130, 130, 140))
        else:
            d.text((16, y), text, font=f, fill=(205, 210, 215))
        y += lh
    img.save(png)

def run_lab(lab, render_only=False, only=None):
    wd = os.path.join(ROOT, 'work', f'lab{lab}'); os.makedirs(wd, exist_ok=True)
    ev = os.path.join(ROOT, 'evidence', f'lab{lab}'); os.makedirs(ev, exist_ok=True)
    sc = os.path.join(ROOT, 'screenshots', f'lab{lab}'); os.makedirs(sc, exist_ok=True)
    img = os.path.join(wd, f'MemoryDump_Lab{lab}.raw')
    if not os.path.exists(img):
        os.symlink(os.path.join(HOME, 'memlabs', f'Lab{lab}', f'MemoryDump_Lab{lab}.raw'), img)
    logp = os.path.join(ev, 'log.json')
    log = json.load(open(logp)) if os.path.exists(logp) else {}
    for sid, title, cmd, hl in STEPS[lab]:
        if only and sid not in only: continue
        if not render_only:
            started = datetime.datetime.now(); t0 = time.time()
            print(f'[lab{lab}] {sid} {title} ...', flush=True)
            p = subprocess.run(['bash', '-c', cmd], cwd=wd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', stdin=subprocess.DEVNULL)
            out = p.stdout
            log[sid] = dict(title=title, cmd=cmd, rc=p.returncode, started=started.isoformat(timespec='seconds'), secs=round(time.time() - t0, 1))
            with open(os.path.join(ev, f'{sid}.txt'), 'w') as fh:
                fh.write(f'# Lab {lab} step {sid}: {title}\n# cwd: {wd}\n# started: {log[sid]["started"]}  duration: {log[sid]["secs"]}s  exit code: {p.returncode}\n# $ {cmd}\n\n{out}')
            json.dump(log, open(logp, 'w'), indent=1)
        e = log[sid]
        out = open(os.path.join(ev, f'{sid}.txt')).read().split('\n\n', 1)[1]
        render(lab, sid, title, e['cmd'], out, e['rc'], datetime.datetime.fromisoformat(e['started']), hl, os.path.join(sc, f'{sid}.png'))

if __name__ == '__main__':
    args = sys.argv[1:]; ro = '--render' in args
    for a in args:
        if a.isdigit(): run_lab(int(a), ro)
        elif ':' in a:
            l, ss = a.split(':'); run_lab(int(l), ro, ss.split(','))
