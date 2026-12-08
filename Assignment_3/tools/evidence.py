#!/usr/bin/env python3
"""
evidence.py - runs every step of the SWS405 audio/video demo lab inside demo/,
saves the complete output of each command to evidence/NN.txt and renders a
labelled terminal image of that real output to screenshots/NN.png.

usage:  python3 tools/evidence.py            # run all steps
        python3 tools/evidence.py 07,08      # run selected steps
        python3 tools/evidence.py --render   # re-render screenshots from saved output
"""
import json, os, re, subprocess, sys, time, datetime, textwrap
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import STEPS

# --------------------------------------------------------------------------
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
COLS, MAXLINES, FS = 150, 55, 14

def render(lab, sid, title, cmd, out, rc, started, hl, png):
    f = ImageFont.truetype(FONT, FS); fb = ImageFont.truetype(FONTB, FS); fc = ImageFont.truetype(SANS, 16)
    lh = FS + 5; cw = f.getlength('M')
    cwd = '~/Desktop/TW-assignments/Assignment_3/demo'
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
                out_rows.append((f'   [... {i - prev - 1} lines omitted in screenshot - full output in evidence/{sid}.txt ...]', 'note'))
            out_rows.append(wrapped[i]); prev = i
        if prev < len(wrapped) - 1:
            out_rows.append((f'   [... {len(wrapped) - 1 - prev} more lines - full output in evidence/{sid}.txt ...]', 'note'))
        wrapped = out_rows
    rows += wrapped
    rows.append((f'┌──(kp@kali)-[{cwd}]', 'prompt')); rows.append(('└─$ ▌', 'cmd'))
    W = int(40 + cw * COLS); capH = 44; barH = 30
    H = capH + barH + 16 + lh * len(rows) + 16
    img = Image.new('RGB', (W, H), (255, 255, 255)); d = ImageDraw.Draw(img)
    d.text((14, 12), f'Figure {int(sid)}  -  Step {int(sid)}: {title}', font=fc, fill=(20, 20, 20))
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

def run(only=None, render_only=False):
    wd = os.path.join(ROOT, 'demo'); ev = os.path.join(ROOT, 'evidence'); sc = os.path.join(ROOT, 'screenshots')
    os.makedirs(ev, exist_ok=True); os.makedirs(sc, exist_ok=True)
    logp = os.path.join(ev, 'log.json')
    log = json.load(open(logp)) if os.path.exists(logp) else {}
    for sid, title, cmd, hl in STEPS:
        if only and sid not in only: continue
        if not render_only:
            started = datetime.datetime.now(); t0 = time.time()
            print(f'{sid} {title} ...', flush=True)
            p = subprocess.run(['bash', '-c', cmd], cwd=wd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors='replace', stdin=subprocess.DEVNULL)
            log[sid] = dict(title=title, cmd=cmd, rc=p.returncode, started=started.isoformat(timespec='seconds'), secs=round(time.time() - t0, 1))
            with open(os.path.join(ev, f'{sid}.txt'), 'w') as fh:
                fh.write(f'# Step {sid}: {title}\n# cwd: {wd}\n# started: {log[sid]["started"]}  duration: {log[sid]["secs"]}s  exit code: {p.returncode}\n# $ {cmd}\n\n{p.stdout}')
            json.dump(log, open(logp, 'w'), indent=1)
        e = log[sid]
        out = open(os.path.join(ev, f'{sid}.txt')).read().split('\n\n', 1)[1]
        render(0, sid, title, e['cmd'], out, e['rc'], datetime.datetime.fromisoformat(e['started']), hl, os.path.join(sc, f'{sid}.png'))

if __name__ == '__main__':
    a = sys.argv[1:]; ro = '--render' in a; a = [x for x in a if x != '--render']
    run(a[0].split(',') if a else None, ro)
