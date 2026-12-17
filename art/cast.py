"""Act 1 cast: front-facing 16x24 sprites built from Bram's body with unique heads, outfits and accessories."""
import sys
import os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from PIL import Image, ImageDraw, ImageFont
from art import C, BASE, BRAM

BODY = BRAM[9:]          # rows 9..23 of the shared body

CAST = {
    'Lina': dict(
        head=["................", "................", ".....kkkkkk.....", "....kRRrRRRk....", "...kRRRrRRRRk...",
              "...kRrSSSSrRk...", "...kRsSSSSsRk...", "...kRSeSSeSRk...", "...kRsSppSsRk..."],
        body9="..kkRRsSSsRRkk..",
        pal={'R': 'plum', 'r': 'ink', 'p': 'peach', 'c': 'dusk', 'C': 'slate', 'L': 'grey', 'g': 'tan', 'G': 'sand', 'W': 'white',
             'd': 'skin', 'D': 'skin', 'y': 'brown', 'Y': 'clay', 'f': 'plum', 'F': 'brown'},
        extra=[(12, y, 'plum') for y in range(9, 15)] + [(13, y, 'ink') for y in range(10, 15)] + [(12, 15, 'red'), (13, 15, 'red')],
        note='daughter, 17'),
    'Teo': dict(
        head=["................", "................", ".....kkkkkk.....", "....kRrRRrRk....", "...kRRRRrRRRk...",
              "...krRSSSSRrk...", "...kRsSSSSsRk...", "...ksSeSSeSsk...", "...ksSSppSSsk..."],
        body9="..kVVVsSSsVVVk..",
        pal={'R': 'brown', 'r': 'plum', 'p': 'peach', 'V': 'red', 'c': 'brown', 'C': 'clay', 'L': 'tan', 'g': 'dusk', 'G': 'sand',
             'W': 'white', 'd': 'skin', 'D': 'skin', 's': 'skin2', 'S': 'skin'},
        child=True, note='son, 14'),
    'Old Mags': dict(
        head=["................", "......kkk.......", ".....kWGWk......", "....kkGWGkk.....", "...kGWGGGWGk....",
              "...kGsSSSSsGk...", "...kGSsSSsSGk...", "...kSSeSSeSSk...", "...ksSSssSSsk..."],
        body9="..kPPPksSkPPPk..",
        pal={'W': 'white', 'G': 'silver', 'P': 'rose', 'c': 'purple', 'C': 'rose', 'L': 'peach', 'g': 'plum', 'G2': 'brown',
             'd': 'skin2', 'D': 'skin'},
        body_pal={'G': 'brown', 'W': 'clay', 'g': 'plum'},
        extra=[(14, y, 'brown') for y in range(11, 24)] + [(13, 11, 'brown'), (13, 10, 'tan')],
        note='fence, the Warren'),
    'Hob': dict(
        head=["................", "................", ".....kkkkkk.....", "....kSSSSSSk....", "...kSSSWSSSSk...",
              "...kgQgkkgQgk...", "...ksSSSSSSsk...", "...ksSeSSeSsk...", "...ksOOOOOOsk..."],
        body9="..kkOOOtOOOOkk..",
        pal={'W': 'white', 'g': 'slate', 'Q': 'cyan', 'O': 'orange', 't': 'rust', 'c': 'brown', 'C': 'clay', 'L': 'tan'},
        body_pal={'g': 'dusk', 'G': 'slate', 'W': 'grey', 'y': 'gold', 'Y': 'orange', 'd': 'orange', 'D': 'rust'},
        extra=[(5, 14, 'silver'), (10, 14, 'grey'), (6, 15, 'grey')],
        note='tinker, crafting'),
    'Quiet Nell': dict(
        head=["......kkkk......", ".....kcCCck.....", "....kcCLLCck....", "...kcCLLLLCck...", "...kcCCCCCCck...",
              "...kccddddcck...", "...kcdsSSsdck...", "...kcSeSSeSck...", "...kcnnnnnnck..."],
        body9="..kkccnnnncckk..",
        pal={'c': 'deep', 'C': 'forest', 'L': 'leaf', 'd': 'ink', 'n': 'night', 'e': 'yellow'},
        body_pal={'g': 'night', 'G': 'dusk', 'W': 'slate', 'y': 'dusk', 'Y': 'night', 'd': 'night', 'D': 'night'},
        note='pickpocket, stealth'),
    'Sim': dict(
        head=["................", "................", "....kkkkkkkk....", "...kBBBBBBBBk...", "..kbBBBBBBBBbbk.",
              "...krSSSSSSrk...", "...ksSSSSSSsk...", "...ksSeSSeSsk...", "...ksSSnnSSsk..."],
        body9="..kkcsdddsckk...",
        pal={'B': 'clay', 'b': 'brown', 'r': 'plum', 'n': 'skin2', 'd': 'skin2', 'c': 'dusk', 'C': 'slate', 'L': 'grey'},
        body_pal={'g': 'brown', 'G': 'tan', 'W': 'sand', 'd': 'skin2', 'D': 'skin2'},
        extra=[(2, 9, 'grey'), (3, 9, 'grey'), (1, 10, 'grey'), (2, 10, 'silver'), (3, 10, 'grey'), (1, 9, 'pink'), (4, 10, 'grey'), (5, 11, 'peach'),
               (1, 11, 'ink')],
        note='ratcatcher'),
    'Brack': dict(
        head=["................", "................", ".....kkkkkk.....", "....kSSSSSSk....", "...kSSSSSSVSk...",
              "...ksSSSSVSsk...", "...kssSSVSSsk...", "...ksSeSSeSsk...", "...ksSSSSSSsk..."],
        body9="..kkcsddddsckk..",
        pal={'V': 'peach', 'd': 'skin2', 'c': 'slate', 'C': 'grey', 'L': 'silver'},
        body_pal={'g': 'wine', 'G': 'red', 'W': 'peach', 'y': 'brown', 'Y': 'plum', 'd': 'skin2', 'D': 'skin2'},
        wide=True, note='deserter'),
    'Wren': dict(
        head=["............W...", "...........kW...", ".....kkkkkkW....", "....kWWGWWWk....", "...kWGWWWGWWk...",
              "...kGsSSSSsGk...", "...kGSSSSSSGk...", "...ksYeYYeYsk...", "...ksSSppSSsk..."],
        body9="..kkcsSSSSsckk..",
        pal={'W': 'white', 'G': 'silver', 'Y': 'gold', 'p': 'peach', 'c': 'navy', 'C': 'blue', 'L': 'cyan'},
        body_pal={'g': 'tan', 'G': 'sand', 'W': 'white', 'S': 'skin', 's': 'night', 'd': 'skin', 'D': 'skin'},
        note='forger, papers'),
    'Reeve Halden': dict(
        head=["..........W.....", "......kkkkWk....", ".....kVVVVVk....", "...kkVVVVVVVkk..", "..kVVVVVVVVVVk..",
              "...ksSSSSSSsk...", "...kSSSSSSSSk...", "...kSSeSSeSSk...", "...ksSSppSSsk..."],
        body9="..kFFFsSSsFFFk..",
        pal={'W': 'white', 'F': 'tan', 'V': 'wine', 'p': 'rose', 'c': 'wine', 'C': 'red', 'L': 'peach'},
        body_pal={'g': 'plum', 'G': 'gold', 'W': 'yellow', 'y': 'gold', 'Y': 'orange', 'd': 'skin', 'D': 'skin'},
        wide=True, note='ruler of the home town'),
    'Ledger clerk': dict(
        head=["................", "................", ".....kkkkkk.....", "....knnnnnnk....", "...knnnnnnnnk...",
              "...krSSSSSSrk...", "...ksSSSSSSsk...", "...ksSeSSeSsk...", "...ksSSkkSSsk..."],
        body9="..kkcsSSSSsckk..",
        pal={'n': 'ink', 'r': 'night', 'c': 'ink', 'C': 'night', 'L': 'dusk'},
        body_pal={'g': 'slate', 'G': 'grey', 'W': 'silver', 'd': 'skin', 'D': 'skin'},
        extra=[(x, y, 'wine') for x in range(11, 15) for y in range(13, 18)] + [(x, 13, 'red') for x in range(11, 15)] + [(x, 15, 'gold') for x in range(11, 15)],
        note='keeps the books'),
}

PIP = ["..........kk..", ".........kTTk.", "........kTTeTkk", "k.......kTTTTnk", "Tk.kkkkkkTTTkk.", ".kTTTTTTTTTTk..",
       ".kTtTTTTTTTtk..", ".kTtkTTTTkTtk..", ".kTk.kTk.kTk...", ".kk..kk..kk...."]


def build(name, d):
    rows = d['head'] + [d['body9']] + BODY[1:]
    pal = dict(BASE); pal['p'] = 'peach'
    pal.update(d.get('body_pal', {})); pal.update(d['pal'])
    if d.get('body_pal'):
        # head palette wins for head rows, body palette for body rows
        pass
    im = Image.new('RGBA', (16, 24))
    for y, row in enumerate(rows):
        p = dict(BASE); p['p'] = 'peach'
        if y < 10: p.update(d.get('body_pal', {})); p.update(d['pal'])
        else: p.update(d['pal']); p.update(d.get('body_pal', {}))
        for x, ch in enumerate(row):
            if ch != '.' and ch in p: im.putpixel((x, y), C[p[ch]])
    for (x, y, c) in d.get('extra', []): im.putpixel((x, y), C[c])
    if d.get('child'):
        keep = [r for i, r in enumerate(range(24)) if i not in (12, 16, 18)]
        out = Image.new('RGBA', (16, 24))
        for ny, oy in enumerate(keep):
            for x in range(16): out.putpixel((x, ny + 3), im.getpixel((x, oy)))
        im = out
    if d.get('wide'):  # broader shoulders: push the outer columns out by one pixel from row 10 down
        out = im.copy()
        for y in range(10, 20):
            for x in range(0, 8): out.putpixel((x, y), im.getpixel((x + 1, y)) if x < 7 else im.getpixel((x, y)))
            for x in range(15, 8, -1): out.putpixel((x, y), im.getpixel((x - 1, y)))
        im = out
    return im


def pip():
    pal = {'k': 'plum', 'T': 'tan', 't': 'clay', 'e': 'ink', 'n': 'ink'}
    im = Image.new('RGBA', (16, 10))
    for y, row in enumerate(PIP):
        for x, ch in enumerate(row):
            if ch != '.': im.putpixel((x, y), C[pal[ch]])
    return im


if __name__ == '__main__':
    S = 6
    names = list(CAST) + ['Pip']
    cols = 6
    cw, ch = 16 * S + 40, 24 * S + 60
    rows = (len(names) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * cw, rows * ch + 20), C['night'][:3])
    dr = ImageDraw.Draw(sheet)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 15)
    f2 = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 11)
    for i, n in enumerate(names):
        im = pip() if n == 'Pip' else build(n, CAST[n])
        big = im.resize((im.width * S, im.height * S), Image.NEAREST)
        x0, y0 = (i % cols) * cw, (i // cols) * ch + 10
        bx = x0 + (cw - big.width) // 2
        by = y0 + 24 * S - big.height
        sheet.paste(big, (bx, by), big)
        tw = dr.textlength(n, font=f); dr.text((x0 + (cw - tw) / 2, y0 + 24 * S + 6), n, fill=C['sand'][:3], font=f)
        note = 'family dog' if n == 'Pip' else CAST[n]['note']
        tw = dr.textlength(note, font=f2); dr.text((x0 + (cw - tw) / 2, y0 + 24 * S + 26), note, fill=C['grey'][:3], font=f2)
    sheet.save(HERE + '/cast_sheet.png')
    print('ok')
