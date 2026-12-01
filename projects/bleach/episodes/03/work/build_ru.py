import re, sys
from PIL import ImageFont

SRC = 'full.ass'
ALL = '--all' in sys.argv
OUT = 'rus_all.ass' if ALL else 'rus_18.ass'
FONT = '../../../materials/fonts/PTSans-Bold.ttf'
ROLE = {
    'signs': '../../../materials/fonts/ShantellSans-Bold.ttf',
    'sign_light': '../../../materials/fonts/ShantellSans-Light.ttf',
    'intro': '../../../materials/fonts/ArnovaITCRU.ttf',
    'soul': '../../../materials/fonts/SubwayNovellaRU.ttf',
    'profile': '../../../materials/fonts/FOT_Greco_Std_DB_Strp.otf',
    'poem': '../../../materials/fonts/ArnovaITCRU.ttf',
    'op': '../../../materials/fonts/PaperJohnnyEinsRU.ttf',
    'ed': '../../../materials/fonts/Caveat.ttf',
    'dialogue': FONT,
}

def role_font(style, raw):
    if '\\fnVademecum' in raw: return ROLE['sign_light']
    if '\\fnSML FAT MARKER' in raw: return ROLE['signs']
    if '\\fnDFGGanShinKei-W7' in raw: return ROLE['signs']
    if '\\fnInternational Playboy' in raw: return ROLE['signs']
    if '\\fnArnovaITC TT' in raw: return ROLE['intro']
    if '\\fnSubway Novella' in raw: return ROLE['soul']
    if '\\fnFOT-Greco' in raw: return FONT
    if style == 'Poem': return ROLE['poem']
    if style.startswith('Bleach ED 01 - Romanji'): return ROLE['ed']
    if style.startswith('Bleach OP 01 - English'): return ROLE['op']
    if style.startswith('Bleach OP 01 - Romanji'): return ROLE['op']
    if style.startswith('Bleach ED 01 - English'): return ROLE['ed']
    return ROLE['dialogue']

def font_tag(style, raw):
    if '\\fnVademecum' in raw: return '{\\fnShantell Sans Light}'
    if '\\fnSML FAT MARKER' in raw: return '{\\fnShantell Sans}'
    if '\\fnDFGGanShinKei-W7' in raw: return '{\\fnShantell Sans}'
    if '\\fnInternational Playboy' in raw: return '{\\fnShantell Sans}'
    if '\\fnArnovaITC TT' in raw: return '{\\fnArnova ITC RU}'
    if '\\fnSubway Novella' in raw: return '{\\fnSubway Novella RU}'
    if '\\fnFOT-Greco' in raw: return ''
    return ''

def W(s, size, font=None):
    if not s: return 0
    f = ImageFont.truetype(font or FONT, size)
    return f.getlength(s)

tag_re = re.compile(r'\{([^}]*)\}')
ann_re = re.compile(r'\{([^}\\]*)\}')

def visible(raw):
    return tag_re.sub('', raw).strip()

# ---------- translations ----------
uniq_text = {}
for line in open('uniq.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) < 5 or p[0] == 'id': continue
    uniq_text[int(p[0])] = p[4]

tr = {}
for fn in ('ru1.tsv','ru2.tsv','ru3.tsv'):
    for line in open(fn, encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) < 2: continue
        tr[int(p[0])] = p[1]

soft = {}
try:
    for line in open('soft.tsv', encoding='utf-8'):
        p = line.rstrip('\n').split('\t', 1)
        if len(p) == 2 and p[0].isdigit():
            soft[int(p[0])] = p[1]
except FileNotFoundError:
    pass

text2ru = {}
for i, t in uniq_text.items():
    if ALL and i in soft:
        text2ru[t] = soft[i]
    elif i in tr and tr[i]:
        text2ru[t] = tr[i]

# В эпизоде 02 карточки профиля нет.
PROFILE_EN = '\0'
PROFILE_RU = ''

def cut_ru(full, frac):
    # keep \N tokens, cut after frac of visible chars
    total = len(full.replace('\\N',''))
    target = max(1, round(total*frac))
    out=[]; cnt=0; i=0
    while i < len(full):
        if full.startswith('\\N', i):
            out.append('\\N'); i+=2; continue
        if cnt >= target: break
        out.append(full[i]); cnt+=1; i+=1
    s=''.join(out).rstrip('\\N ').rstrip('\\N')
    return s

INTRO = {
 'We have no form, therefore we fear it.',
 'Yet because we are formless, we revere it.',
 'Thus fell the blade of fate.',
}

SEG = {
 'Wholes':'Целые','(Good Spirits)':'(добрые духи)',
 'Hollows':'Пустые','(Bad Spirits)':'(злые духи)',
 'If I were the rain,':'Если бы я был дождём,',
 'that which joins the earth and the sky':'тем, что соединяет землю и небо,',
 'who would otherwise never touch,':'которые иначе никогда не встретятся,',
 'could I join two hearts as well?':'смог бы я соединить и два сердца?',
}

def is_profile_prefix(key):
    a = key.replace('\\N','').strip()
    b = PROFILE_EN.replace('\\N','').strip()
    return b.startswith(a)

def profile_ru(frac):
    return cut_ru(PROFILE_RU, frac)


def replace_poem_tags(body, ru):
    """Сохраняет inline-теги оригинала (например, \alpha-раскрытие) в стихе."""
    tags = re.findall(r'\{[^}]*\}', body)
    if tags and '\\N\\N' in ru:
        first, rest = ru.split('\\N\\N', 1)
        ru = first + '\\N\\N' + ''.join(tags) + rest
    return ru

# ---------- styles ----------
orig_size = {'Main':38,'Secondary':38,'Thoughts':38,'Flashbacks':38,'Note':30,'Poem':25,
             'Bleach OP 01 - English':34,'Bleach ED 01 - English':40}
new_style = {
 'Main':        ('PT Sans', 32, -1, 0),
 'Secondary':   ('PT Sans', 32, -1, 0),
 'Thoughts':    ('PT Sans', 32, -1, 0),
 'Flashbacks':  ('PT Sans', 32, -1, 0),
 'Note':        ('PT Sans', 28, -1, 0),
 'Poem':        ('Arnova ITC RU', 34, 0, -1),
 'Bleach OP 01 - English': ('Paper Johnny Eins RU', 32, -1, 0),
 'Bleach OP 01 - Romanji': ('Paper Johnny Eins RU', 36, 0, 0),
 'Bleach ED 01 - English': ('Caveat', 38, -1, 0),
 'Bleach ED 01 - Romanji': ('Caveat', 38, 0, 0),
}

lines = open(SRC, encoding='utf-8-sig').read().split('\n')
out_styles = []
in_styles = False
st_fmt = None
for ln in lines:
    if ln.startswith('[') and ln.strip() == '[V4+ Styles]':
        in_styles = True; out_styles.append(ln); continue
    if in_styles and ln.startswith('Format:'):
        st_fmt = [x.strip() for x in ln[7:].split(',')]; out_styles.append(ln); continue
    if in_styles and ln.startswith('Style:'):
        p = [x.strip() for x in ln[6:].split(',')]
        d = dict(zip(st_fmt, p))
        name = d['Name']
        if name in new_style:
            fn_, sz, bold, ital = new_style[name]
            d['Fontname']=fn_; d['Fontsize']=str(sz); d['Bold']=str(bold); d['Italic']=str(ital)
            if name in ('Main','Secondary','Thoughts','Flashbacks'):
                d['MarginL']='60'; d['MarginR']='60'
            if name == 'Thoughts':
                d['PrimaryColour']='&H00D2D2D2'
            if name == 'Bleach ED 01 - English':
                d['Fontsize']='38'
                d['Outline']='2.4'
                d['PrimaryColour']='&H00FFFFFF'
                d['OutlineColour']='&H00000000'
        out_styles.append('Style: ' + ','.join(d[k] for k in st_fmt))
        continue
    if in_styles and ln.startswith('[') and ln.strip() != '[V4+ Styles]':
        in_styles = False
    out_styles.append(ln)

# ---------- helpers ----------
def clean_lead(lead):
    # drop fontname overrides and invisible annotation/comment blocks
    lead = re.sub(r'\{(?![\\])[^}]*\}', '', lead)
    return re.sub(r'\\fn[^\\}]*', '', lead)

def split_balanced(words, k, size, font=None):
    n=len(words)
    if k<1 or k>n: return None
    # dp[i][j] = min possible max width using j lines for first i words
    INF=1e18
    dp=[[INF]*(k+1) for _ in range(n+1)]
    cut=[[0]*(k+1) for _ in range(n+1)]
    dp[0][0]=0
    for j in range(1,k+1):
        for i in range(1,n+1):
            for p in range(j-1,i):
                w=W(' '.join(words[p:i]),size,font)
                v=max(dp[p][j-1],w)
                if v<dp[i][j]:
                    dp[i][j]=v; cut[i][j]=p
    if dp[n][k]>=INF: return None
    lines=[]; i=n; j=k
    while j>0:
        p=cut[i][j]; lines.append(' '.join(words[p:i])); i=p; j-=1
    return list(reversed(lines)), dp[n][k]

PREP = {'в','во','и','с','со','на','по','к','ко','у','о','об','обо','не','но','а','за','из','от','до','же','ли','бы','при','для','над','под','без','что','как'}

def fix_preps(lines):
    for i in range(len(lines)-1):
        for _ in range(4):
            ws = lines[i].split(' ')
            if len(ws) > 1 and ws[-1].lower().strip('—,.!?…') in PREP:
                lines[i] = ' '.join(ws[:-1])
                lines[i+1] = ws[-1] + ' ' + lines[i+1]
            else:
                break
    return lines

def wrap(text, maxw, size, font=None, maxlines=3):
    parts = text.split('\\N')
    out=[]
    for part in parts:
        words=[w for w in part.split(' ') if w]
        if not words: continue
        best=None
        for k in range(1,min(maxlines,len(words))+1):
            r=split_balanced(words,k,size,font)
            if not r: continue
            lines,mx=r
            if mx<=maxw:
                best=lines; break
            if best is None: best=lines
        out += best
    return fix_preps(out)

def layout_dialogue(ru, maxw, size, font=None):
    for s in (size, size-1, size-2, size-3):
        lines_ = wrap(ru, maxw, s, font)
        if len(lines_) <= 3:
            return '\\N'.join(lines_), (s if s != size else None), len(lines_)
    return '\\N'.join(wrap(ru, maxw, size-4, font)), size-4, 99

def max_line_w(text, size, font=None):
    return max((W(x, size, font) for x in text.split('\\N')), default=0)

out_final=[]
profile_fs=None
if 'PROFILE_FS' in globals(): pass

for ln in out_styles:
    if not ln.startswith('Dialogue:'):
        out_final.append(ln)
        continue
    p = ln[9:].split(',',9)
    p = [x.strip() if i<9 else x for i,x in enumerate(p)]
    layer,start,end,style,name,ml,mr,mv,eff,raw = p
    key = tag_re.sub('', raw).strip()
    if not key or re.search(r'\\p\d', raw):
        out_final.append(ln); continue

    # leading tag blocks
    lead=''
    m = re.match(r'(?:\{[^}]*\})+', raw)
    if m: lead = m.group(0)
    body = raw[len(lead):]
    rf = role_font(style, raw)
    ftag = font_tag(style, raw)

    # ED: английские строки в дорожке Romanji — оставляем оригинал и добавляем русский
    if style == 'Bleach ED 01 - Romanji' and key in text2ru:
        out_final.append(ln)
        lead2 = clean_lead(lead)
        lines_ = wrap(text2ru[key], 688, 38, ROLE['ed'])
        newtext = lead2 + '{\\c&HFFFFFF&\\3c&H000000&\\bord2\\fs32\\pos(30,548)}' + '\\N'.join(lines_)
        out_final.append('Dialogue: ' + ','.join([layer,start,end,'Bleach ED 01 - English',name,ml,mr,mv,eff,newtext]))
        continue

    ru = None
    if is_profile_prefix(key):
        frac = len(key.replace('\\N',''))/max(1,len(PROFILE_EN.replace('\\N','')))
        ru = profile_ru(frac)
    elif key in text2ru:
        ru = text2ru[key]
    elif key in SEG:
        ru = SEG[key]

    if ru is None:
        out_final.append(ln); continue

    lead = clean_lead(lead)

    # Стих: сохраняем inline-теги, текст берём из translation.tsv.
    if style == 'Poem' and key in text2ru:
        newtext = lead + replace_poem_tags(body, text2ru[key])
        out_final.append('Dialogue: ' + ','.join([layer,start,end,style,name,ml,mr,mv,eff,newtext]))
        continue

    # segment-preserving for poem / sign with mid tags
    need_seg = (style == 'Poem') or key.startswith('Wholes') or key.startswith('Hollows')
    if need_seg and ('{' in body):
        segs = re.split(r'(\{[^}]*\})', body)
        rebuilt=[]
        for s in segs:
            if s.startswith('{'):
                rebuilt.append(s)
            else:
                lead_nl = re.match(r'^(\\N\s*)*', s).group(0)
                trail_m = re.search(r'(\s*\\N)*\s*$', s)
                trail_nl = trail_m.group(0) if trail_m else ''
                core = s[len(lead_nl):len(s)-len(trail_nl)].strip()
                if core in SEG:
                    rebuilt.append(lead_nl + SEG[core] + trail_nl)
                else:
                    rebuilt.append(s)
        newtext = lead + ftag + ''.join(rebuilt)
        out_final.append('Dialogue: ' + ','.join([layer,start,end,style,name,ml,mr,mv,eff,newtext]))
        continue

    # plain replacement
    newtext = lead + ru

    has_pos = '\\pos' in lead
    is_song = style.startswith('Bleach')

    if has_pos:
        S = orig_size.get(style, 38)
        mfs = re.search(r'\\fs(\d+(?:\.\d+)?)', lead)
        if mfs: S = float(mfs.group(1))
        w_en = max_line_w(key, int(S), rf)
        w_ru = max_line_w(ru, int(S), rf)
        if is_profile_prefix(key):
            fs = 18
        else:
            fs = max(12, min(int(S), int(S*w_en/max(1,w_ru))))
        newtext = lead + ftag + '{\\fs%d}' % fs + ru
    elif is_song:
        maxw = 740 if style.startswith('Bleach OP') else 688
        size = 32 if style.startswith('Bleach OP') else 30
        lines_ = wrap(ru, maxw, size, rf)
        if max((W(l, size, rf) for l in lines_), default=0) > maxw:
            for s2 in (26, 24, 22):
                lines_ = wrap(ru, maxw, s2, rf)
                if max((W(l, s2, rf) for l in lines_), default=0) <= maxw:
                    size = s2
                    break
        newtext = lead + (('{\\fs%d}' % size) if size != (32 if style.startswith('Bleach OP') else 30) else '') + '\\N'.join(lines_)
    else:
        maxw = 640
        body_ru, ns, n = layout_dialogue(ru, maxw, 32, FONT)
        newtext = lead + ftag + (('{\\fs%d}'%ns) if ns else '') + body_ru

    out_final.append('Dialogue: ' + ','.join([layer,start,end,style,name,ml,mr,mv,eff,newtext]))

def start_sec(s):
    h,m,rest=s.split(':')
    return int(h)*3600+int(m)*60+float(rest)

head=[]; ev=[]; tail=[]
seen_events=False
for ln in out_final:
    if ln.startswith('Dialogue:') or ln.startswith('Comment:'):
        seen_events=True
        ev.append(ln)
    elif not seen_events:
        head.append(ln)
    else:
        tail.append(ln)
ev.sort(key=lambda l: (start_sec(l.split(',',3)[1]), int(l.split(',',3)[3])) if False else start_sec(l.split(',',3)[1]))
open(OUT,'w',encoding='utf-8').write('\n'.join(head+ev+tail))
print('written', OUT, 'events', sum(1 for l in out_final if l.startswith('Dialogue:')), 'styles', sum(1 for l in out_final if l.startswith('Style:')))
