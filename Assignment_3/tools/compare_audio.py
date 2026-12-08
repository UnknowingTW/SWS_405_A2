#!/usr/bin/env python3
"""compare_audio.py <original.wav> <questioned.wav> [join_seconds]

Objective content comparison (supports the Audacity side-by-side listening step):
 1. Finds where the first part of the questioned file (before the join) occurs in
    the original, using normalised cross-correlation (1.0 = identical waveform).
 2. Slides 0.5 s windows of the part AFTER the join across the whole original and
    reports the best match for each - a low best score means that audio does not
    occur anywhere in the original.
 3. Prints a short-time background-level profile (quietest 20 ms frame in each
    0.25 s window) around the join, to show whether the noise floor jumps.
Both files must have the same sample rate (original_work.wav is resampled to 44.1 kHz)."""
import sys, wave, numpy as np

def load(p):
    w = wave.open(p); sr = w.getframerate(); n = w.getnframes(); ch = w.getnchannels()
    x = np.frombuffer(w.readframes(n), dtype=np.int16).astype(np.float64)
    if ch > 1: x = x.reshape(-1, ch).mean(axis=1)
    return x / 32768.0, sr

def best_match(seg, ref):
    """normalised cross-correlation of seg against every position in ref (FFT)."""
    n = len(seg); L = len(ref) + n
    nfft = 1 << (L - 1).bit_length()
    c = np.fft.irfft(np.fft.rfft(ref, nfft) * np.conj(np.fft.rfft(seg, nfft)), nfft)[:len(ref) - n + 1]
    e = np.sqrt(np.convolve(ref ** 2, np.ones(n), 'valid')) * np.sqrt((seg ** 2).sum())
    r = c / np.maximum(e, 1e-12)
    i = int(np.argmax(r)); return i, float(r[i])

o, sro = load(sys.argv[1]); q, srq = load(sys.argv[2])
J = float(sys.argv[3]) if len(sys.argv) > 3 else 4.44
assert sro == srq, 'sample rates differ'
sr = sro
print(f'original  : {len(o)/sr:6.3f} s @ {sr} Hz')
print(f'questioned: {len(q)/sr:6.3f} s @ {sr} Hz   join tested at {J} s\n')

head = q[: int((J - 0.05) * sr)]
i, r = best_match(head, o)
print(f'[1] questioned 0.00-{J-0.05:.2f} s  ->  best match in original at {i/sr:6.3f} s   correlation = {r:.3f}')

print(f'\n[2] questioned audio AFTER the join vs. the whole original (0.5 s windows):')
t = J + 0.05
while t + 0.5 <= len(q) / sr:
    seg = q[int(t * sr): int((t + 0.5) * sr)]
    if np.sqrt((seg ** 2).mean()) > 0.01:          # skip near-silent windows
        i, r = best_match(seg, o)
        print(f'    {t:5.2f}-{t+0.5:5.2f} s  best match at {i/sr:6.3f} s in original   correlation = {r:.3f}')
    t += 0.5

print('\n[3] background level (quietest 20 ms frame per 0.25 s window), dBFS:')
for name, x in (('questioned', q), ('original  ', o)):
    row = []
    for t in np.arange(J - 1.0, J + 1.0, 0.25):
        w = x[int(t * sr): int((t + 0.25) * sr)]
        f = w[: len(w) // 882 * 882].reshape(-1, 882)
        rms = np.sqrt((f ** 2).mean(axis=1)).min()
        row.append(f'{t:4.2f}s:{20*np.log10(max(rms,1e-9)):6.1f}')
    print(f'    {name}  ' + '  '.join(row))
