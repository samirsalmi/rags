"""A labelled sheet of the Warren cast exactly as the game uses it: each person's
front, back and side frames from godot/assets/sprites/warren_people.png, under
their name. Writes art/warren_cast_ingame.png."""
import os, json
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__))
SPR = os.path.join(HERE, '..', 'godot', 'assets', 'sprites')
NAMES = {'bram_hood': 'Bram (hood up)', 'bram': 'Bram (hood down)', 'mags': 'Old Mags', 'hob': 'Hob', 'nell': 'Quiet Nell',
         'sim': 'Sim', 'brack': 'Brack', 'wren': 'Wren', 'old_man': 'Warren folk: old man', 'woman': 'Warren folk: woman',
         'boy': 'Warren folk: boy', 'merchant': 'Warren folk: merchant'}
s = Image.open(os.path.join(SPR, 'warren_people.png')); m = json.load(open(os.path.join(SPR, 'warren_people.json')))
CW, CH = m['cell']; S = 3; LW = 300
f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 16)
out = Image.new('RGB', (LW + 12 * CW * S + 20, len(m['rows']) * CH * S + 60), (30, 24, 20)); d = ImageDraw.Draw(out)
for lab, x0 in (('Front', 0), ('Back', 4), ('Side', 8)):
    d.text((LW + x0 * CW * S + 10, 14), lab, fill=(160, 150, 135), font=fs)
for i, r in enumerate(m['rows']):
    y = 50 + i * CH * S
    d.text((14, y + CH * S // 2 - 12), NAMES.get(r, r), fill=(254, 174, 52), font=f)
    for dname, base in (('down', 0), ('up', 4), ('side', 8)):
        st, n = m['frames'][r][dname]
        for j in range(n):
            fr = s.crop(((st + j) * CW, i * CH, (st + j + 1) * CW, (i + 1) * CH)).resize((CW * S, CH * S), Image.NEAREST)
            out.paste(fr, (LW + (base + j) * CW * S, y), fr)
out.save(os.path.join(HERE, 'warren_cast_ingame.png'))
print('ok')
