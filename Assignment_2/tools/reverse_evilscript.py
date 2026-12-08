#!/usr/bin/env python3
"""reverse_evilscript.py <vip.txt>
evilscript.py did:  vip.txt = base64( ''.join(chr(ord(c) ^ 3) for c in secret) )
Reverse:            secret  = ''.join(chr(b ^ 3) for b in base64decode(vip.txt))"""
import base64, sys
data = open(sys.argv[1], 'rb').read().rstrip(b'\x00').strip()
print("vip.txt contents :", data.decode())
xored = base64.b64decode(data)
print("after base64 -d  :", xored)
print("after XOR 3      :", ''.join(chr(b ^ 3) for b in xored))
