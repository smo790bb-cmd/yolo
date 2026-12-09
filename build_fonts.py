# يبني خط Cairo (عربي + إنكليزي) من حزمة npm: npm i @fontsource/cairo
import os
from fontTools.ttLib import TTFont
from fontTools import merge
os.makedirs('fonts', exist_ok=True)
for w in ['400', '700', '900']:
    paths = []
    for sub in ['arabic', 'latin']:
        f = TTFont(f'node_modules/@fontsource/cairo/files/cairo-{sub}-{w}-normal.woff'); f.flavor = None
        p = f'fonts/c_{sub}_{w}.ttf'; f.save(p); paths.append(p)
    merge.Merger().merge(paths).save(f'fonts/cairo{w}.ttf')
print('fonts ready')
