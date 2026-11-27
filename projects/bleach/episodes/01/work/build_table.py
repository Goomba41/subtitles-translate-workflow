"""Собирает translation.tsv из uniq/src + ru-файлов и добавляет speaker/addressee.
Правила: для каждой реплики указываем говорящего и адресата; это нужно для
согласования по полу и для голосов персонажей."""
import re

tag = re.compile(r'\{[^}]*\}')

ru = {}
for fn in ('ru1.tsv', 'ru2.tsv', 'ru3.tsv'):
    for line in open(fn, encoding='utf-8'):
        p = line.rstrip('\n').split('\t', 1)
        if len(p) == 2 and p[0].isdigit():
            ru[int(p[0])] = p[1]

soft = {}
for line in open('soft.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t', 1)
    if len(p) == 2 and p[0].isdigit():
        soft[int(p[0])] = p[1]

uniq = {}
for line in open('uniq.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) >= 5 and p[0].isdigit():
        uniq[int(p[0])] = p[4]

meta = {}
for line in open('src.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) < 4 or not p[0].isdigit():
        continue
    meta.setdefault(tag.sub('', p[3]).strip(), (p[2], p[1]))

speakers = {}
try:
    for line in open('../dialogue-list.tsv', encoding='utf-8'):
        p = line.rstrip('\n').split('\t')
        if len(p) >= 7 and p[0].isdigit():
            speakers[int(p[0])] = (p[4], p[6])
except FileNotFoundError:
    pass

strong = re.compile(r'гад|ублюд|мраз|сволоч|твою мать|чёрт|псих|паразит|придур|сопляк|сдохни', re.I)

with open('../translation.tsv', 'w', encoding='utf-8') as f:
    f.write("id\tstart\tstyle\ten\tru\tregister\tru_soft\tspeaker\taddressee\n")
    for i in sorted(uniq):
        en = uniq[i]
        r = ru.get(i, '')
        reg = 'strong' if (r and strong.search(r)) else 'neutral'
        st, style = meta.get(en, ('', ''))
        s, d = speakers.get(i, ('', ''))
        f.write(f"{i}\t{st}\t{style}\t{en}\t{r}\t{reg}\t{soft.get(i,'')}\t{s}\t{d}\n")
print('ok')
