from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

SRC = '../../../materials/fonts/ShantellSans-Variable.ttf'
OUT = '../../../materials/fonts/ShantellSans-Bold.ttf'

f = TTFont(SRC)
inst = instantiateVariableFont(f, {'wght': 700, 'BNCE': 40, 'INFM': 50, 'SPAC': 0})
for rec in inst['name'].names:
    if rec.nameID == 1:
        rec.string = 'Shantell Sans'
    elif rec.nameID == 2:
        rec.string = 'Bold'
    elif rec.nameID == 4:
        rec.string = 'Shantell Sans Bold'
    elif rec.nameID == 6:
        rec.string = 'ShantellSans-Bold'
    elif rec.nameID == 16:
        rec.string = 'Shantell Sans'
inst['OS/2'].usWeightClass = 700
inst['OS/2'].fsSelection = (inst['OS/2'].fsSelection & ~(1 << 6)) | (1 << 5)
inst['head'].macStyle |= 1
inst.save(OUT)
print('saved', OUT)
