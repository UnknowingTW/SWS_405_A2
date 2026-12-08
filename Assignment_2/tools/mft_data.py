#!/usr/bin/env python3
"""mft_data.py <mftparser.txt> <filename>
Finds the MFT record for <filename> in mftparser output, rebuilds the bytes of its
resident $DATA attribute from the hexdump lines, and prints them with CR/LF removed."""
import sys, re
lines = open(sys.argv[1], errors='replace').read().split('\n')
name = sys.argv[2]
for i, l in enumerate(lines):
    if l.rstrip().endswith(name):
        j = i
        while j < len(lines) and not lines[j].startswith('$DATA'):
            if lines[j].startswith('*****'): break
            j += 1
        if j < len(lines) and lines[j].startswith('$DATA'):
            raw = b''
            for h in lines[j + 1:]:
                mm = re.match(r'^[0-9a-f]{10}: ((?:[0-9a-f]{2} ?)+)', h)
                if not mm: break
                raw += bytes.fromhex(mm.group(1).replace(' ', ''))
            print("resident $DATA bytes :", len(raw))
            print("raw                  :", raw)
            print("CR/LF removed        :", raw.replace(b'\r', b'').replace(b'\n', b'').decode())
            break
