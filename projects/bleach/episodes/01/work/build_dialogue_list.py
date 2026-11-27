"""Строит dialogue-list.tsv — диалоговый лист для разметчика/переводчика."""
import re

def sec(t):
    h, m, s = t.split(':')
    return int(h) * 3600 + int(m) * 60 + float(s)

# концы реплик из собранного ASS
ends = {}
for line in open('rus_18.ass', encoding='utf-8'):
    if not line.startswith('Dialogue:'):
        continue
    p = line[9:].split(',', 9)
    style = p[3].strip()
    if style not in ('Main', 'Thoughts'):
        continue
    st = p[1].strip()
    if st not in ends:
        ends[st] = p[2].strip()

GENDER = {
    'Ичиго': 'м', 'Рукия': 'ж', 'Юдзу': 'ж', 'Карин': 'ж', 'Иссин': 'м',
    'дети': 'смеш.', 'призрак': 'неизв.', 'Пустой': 'м', 'семья': 'смеш.',
    'фото': '—', 'дочери': 'ж', 'Митти': 'неизв.',
}

SCENES = [
    (0, 40, 'Вступление'),
    (40, 132, 'Опенинг'),
    (132, 218, 'Улица: Ичиго и дети'),
    (218, 236, 'Мысли Ичиго'),
    (236, 376, 'Дом Куросаки'),
    (394, 536, 'Комната Ичиго: Ичиго и Рукия'),
    (544, 567, 'Призрак и Рукия'),
    (572, 622, 'Рукия объясняет'),
    (622, 656, 'Рукия и Ичиго'),
    (657, 693, 'Ичиго, Юдзу, Карин'),
    (698, 750, 'Нападение Пустого'),
    (779, 900, 'Рукия и Ичиго'),
    (901, 1000, 'Финал: Рукия, Ичиго, Пустой'),
    (1020, 1077, 'Эндинг'),
    (1083, 1200, 'Стих'),
]

def scene_of(t):
    for a, b, name in SCENES:
        if a <= t < b:
            return name
    return ''

rows = []
for line in open('../translation.tsv', encoding='utf-8'):
    p = line.rstrip('\n').split('\t')
    if len(p) < 9 or p[0] == 'id':
        continue
    i, start, style, en, ru, reg, soft, sp, addr = p[:9]
    if not sp:
        continue
    t = sec(start)
    end = ends.get(start, '')
    note = ''
    if style == 'Thoughts':
        note = 'мысли'
    if i == '79':
        note = 'две реплики'
    on = 'за кадром' if style == 'Thoughts' else 'на экране'
    rows.append((int(i), start, end, scene_of(t), sp, GENDER.get(sp, ''), addr, GENDER.get(addr, ''), on, reg, ru, note))

rows.sort(key=lambda r: sec(r[1]))
with open('../dialogue-list.tsv', 'w', encoding='utf-8') as f:
    f.write("id\tstart\tend\tscene\tspeaker\tspeaker_gender\taddressee\taddressee_gender\ton_screen\tregister\tru\tnote\n")
    for r in rows:
        f.write('\t'.join(str(x) for x in r) + '\n')
print('rows', len(rows))
