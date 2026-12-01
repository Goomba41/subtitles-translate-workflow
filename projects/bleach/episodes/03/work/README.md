# Сборка ASS — эпизод 03 «Розовощёкий попугай»

## Входные файлы

| Файл | Откуда |
|---|---|
| `full.ass` | `../../../scripts/prepare_source.py` |
| `dub.ass` | `prepare_source.py` |
| `src.tsv`, `uniq.tsv` | `prepare_source.py` |
| `skeleton.tsv` | `build_dialogue_skeleton.py` |
| `../translation.tsv` | перевод (единый источник) |
| `ru1/2/3.tsv`, `soft.tsv` | `apply_translation.py` |
| `../../../materials/fonts/*.ttf` | `fetch_fonts.sh` + локальная сборка |

`full.ass`, `src.tsv`, `uniq.tsv`, `skeleton.tsv`, `rus_*.ass` в git не хранятся.

## Сборка

```bash
# после правок translation.tsv
python apply_translation.py
python build_ru.py
python build_ru.py --all
```

Проверки:

```bash
python ../../../scripts/check_translation.py --translation ../translation.tsv --expected 615
python ../../../scripts/check_dialogue.py --dialogue-list ../dialogue-list.tsv
python ../../../scripts/check_gender.py --translation ../translation.tsv --dialogue-list ../dialogue-list.tsv
python ../../../scripts/check_length.py --translation ../translation.tsv
```

## Особенности эп. 03

- Вывески:
  - `DFGGanShinKei-W7` «Way, Way Older» → **Shantell Sans Bold** («Намного, намного старше», 3 строки);
  - `Vademecum` «Living World / Hollows / Soul Society» → **Shantell Sans Light**;
  - `SML FAT MARKER` «Undetectable / Detectable» → **Shantell Sans Bold** («Скрыт / Виден»).
- `build_ru.py` уже маппит эти `\fn` на Shantell; `mux_episode.sh` вкладывает
  оба веса.
- 865 событий, 615 уникальных текстов; OP/ED совпадают с эп. 01/02 —
  можно брать из `translation-memory.tsv`.
- Карточки профиля и старых вывесок `Wholes/Hollows` в этой серии нет.

## Проверка

- ключевые кадры: 4:28 (Way, Way Older), 10:02–10:07 (схема),
  OP/ED, стих, диалоги.
- для нескольких кадров — `../../../scripts/contact_sheet.sh file.mkv out.png 6 ...`.

## Финальная сборка

```bash
EP="/path/to/03 - The Pink-Cheeked Cockatiel"
MKVMERGE=/tmp/opencode/bin/mkvmerge RUS18_LABEL="Russian [16+/18+]" \
  ./scripts/mux_episode.sh "$EP/03 - The Pink-Cheeked Cockatiel.mkv" \
  episodes/03/work/rus_18.ass episodes/03/work/rus_all.ass \
  "$EP/03 - The Pink-Cheeked Cockatiel.rus.mkv" \
  materials/covers/episode-03.png
```
