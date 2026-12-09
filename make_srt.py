import json
T = json.load(open('./timeline.json'))
# SRT
def ts(x):
    ms = int(round(x * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
g0 = 18.9  # طول المقدمة بالثواني
i = 1; lines = []
for name, L, dur in T:
    for sp, tx, a, b in L:
        who = 'أحمد' if sp == 'ahmed' else 'روبو'
        lines.append(f'{i}\n{ts(g0 + a)} --> {ts(g0 + b)}\n{who}: {tx}\n'); i += 1
    g0 += dur
open('./out/YOLO script.srt', 'w', encoding='utf-8').write('\n'.join(lines))
print('subtitles ready')
