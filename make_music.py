# موسيقى خلفية مولّدة بالكود (بدون ملفات خارجية). الاستخدام: python3 make_music.py <طول الفيديو بالثواني>
import sys, wave, numpy as np
SR = 44100; total = float(sys.argv[1]); N = int(total * SR) + SR; out = np.zeros(N)
def add(sig, at):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); out[i:j] += sig[:j - i]
def note(f, dur, amp, kind):
    n = int(dur * SR); t = np.arange(n) / SR
    if kind == 'pluck': w = np.sin(2*np.pi*f*t) + 0.3*np.sin(4*np.pi*f*t); env = np.exp(-t*6)
    else:
        w = sum(np.sin(2*np.pi*f*k*t + k) / k for k in (1, 2, 3)); env = np.minimum(1, t/0.3) * np.minimum(1, (dur-t)/0.4)
    return w * env * amp
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
chords = [[57, 60, 64], [53, 57, 60], [48, 52, 55], [55, 59, 62]]   # Am F C G
beat = 60 / 96; t = 0; k = 0
while t < total + 1:
    ch = chords[k % 4]
    for m in ch: add(note(mtof(m), beat*4, 0.02, 'pad'), t)
    arp = [ch[0]+12, ch[1]+12, ch[2]+12, ch[1]+12, ch[0]+24, ch[2]+12, ch[1]+12, ch[2]+12]
    for i, m in enumerate(arp): add(note(mtof(m), beat*0.6, 0.03, 'pluck'), t + i*beat/2)
    for b in range(4):
        n = int(0.15*SR); tt = np.arange(n)/SR
        add(np.sin(2*np.pi*(90 - 300*tt)*tt) * np.exp(-tt*25) * 0.09, t + b*beat)
        n2 = int(0.05*SR); add(np.random.default_rng(b+k).standard_normal(n2) * np.exp(-np.arange(n2)/SR*80) * 0.012, t + b*beat + beat/2)
    t += beat*4; k += 1
out = out[:int(total*SR)]; out /= np.abs(out).max() / 0.7
fi = int(1.0*SR); out[:fi] *= np.linspace(0, 1, fi); fo = int(2.0*SR); out[-fo:] *= np.linspace(1, 0, fo)
with wave.open('music.wav', 'w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype(np.int16).tobytes())
