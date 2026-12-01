# Пайплайн

## 1. Подготовка

```bash
cd projects/bleach
./scripts/fetch_fonts.sh
mkdir -p episodes/NN/work
python scripts/prepare_source.py \
  --mkv "/path/to/episode.mkv" \
  --work episodes/NN/work
cp episodes/01/work/{apply_translation.py,build_table.py,build_ru.py} \
   episodes/NN/work/
cp ../../skills/translate-subs/references/context-pack-template.md \
   episodes/NN/context-pack.md
cp ../../skills/translate-subs/references/state-template.md \
   episodes/NN/state.md
```

Шрифты лежат в `materials/fonts/`; пути в `build_ru.py` относительные и
сохраняются на той же глубине.

`prepare_source.py` извлекает `full.ass`, `dub.ass`, `src.tsv`, `uniq.tsv`.
Идентификаторы `uniq.tsv` должны совпадать с `translation.tsv`.

## 2. Разметка

```bash
cd episodes/NN/work
python ../../../scripts/build_dialogue_skeleton.py \
  --full full.ass --uniq uniq.tsv --out skeleton.tsv
# spotter заполняет ../dialogue-list.tsv и ../scenes.md
# если разметка разбита на части:
python ../../../scripts/merge_dialogue_parts.py \
  --out ../dialogue-list.tsv ../dialogue-list.part1.tsv ../dialogue-list.part2.tsv
```

Колонки `dialogue-list.tsv`:
`id, start, end, scene, speaker, speaker_gender, addressee, addressee_gender,
on_screen, register, ru, note`.

## 3. Перевод и редактура

`translation.tsv` — источник. Колонки:
`id, start, style, en, ru, register, ru_soft, speaker, addressee`
(при необходимости `ru_profane`).

После правок:

```bash
cd episodes/NN/work
python apply_translation.py   # translation.tsv -> ru1/2/3.tsv + soft.tsv
```

`build_table.py` — только для первичной инициализации `translation.tsv`
из `ru*.tsv` и `dialogue-list.tsv`. После ручных правок его не запускать:
он перезапишет таблицу.

`translation-memory.tsv` — OP/ED и точные повторы. Переводчик применяет
только к полным совпадениям `en` и проверяет контекст.

Проверки (до редактора и после):

```bash
cd projects/bleach
python scripts/check_translation.py --translation episodes/NN/translation.tsv
python scripts/check_dialogue.py --dialogue-list episodes/NN/dialogue-list.tsv
python scripts/check_gender.py --translation episodes/NN/translation.tsv \
  --dialogue-list episodes/NN/dialogue-list.tsv
python scripts/check_length.py --translation episodes/NN/translation.tsv
```

## 4. Сборка ASS

```bash
cd episodes/NN/work
python build_ru.py           # 16+/18+
python build_ru.py --all     # all ages
```

## 5. Сборка mkv

Только `mkvmerge`, не ffmpeg: ffmpeg-муксинг ASS ломает дорожку для libass.

```bash
cd projects/bleach
./scripts/mux_episode.sh \
  "/path/to/episode.mkv" \
  episodes/NN/work/rus_18.ass \
  episodes/NN/work/rus_all.ass \
  "/path/to/episode.rus.mkv" \
  materials/cover.png
```

`mux_episode.sh` использует `--no-attachments`: оригинальные шрифты и обложка
из источника не переносятся. В mkv попадают только используемые шрифты и
`cover.png`.

Если `mkvmerge` не в PATH: `MKVMERGE=/path/to/mkvmerge ./scripts/mux_episode.sh ...`

## 6. Проверка

- `ffprobe`: дорожки, языки, default/forced, вложения.
- `mpv`: ключевые кадры — диалог, мысли, вывеска, опенинг, эндинг, стих.
- Для нескольких кадров — contact sheet:
  `./scripts/contact_sheet.sh file.mkv out.png 6 102 266 1572 1835`.
- Проверять именно воспроизведение, а не только рендер ffmpeg.
- Проверить вложения: только используемые шрифты + `cover.png`.

## 7. Обложка

`cover-designer` делает постер 16:9 по стилю проекта, читает языки из дорожек
и встраивает `cover.png` (без sidecar). Файл — `materials/covers/episode-NN.png`;
путь передаётся в `mux_episode.sh` пятым аргументом. Обложки других серий
не перезаписываются.

Для типовой обложки используй скрипт, а не ручные замеры:

```bash
python scripts/make_cover.py --episode NN --title НАЗВАНИЕ \
  --audio "ja, en" --subs "rus 0+/18+, en, fr"
```

## Подводные камни

- ffmpeg-муксинг ASS: после первого события libass может перестать читать дорожку.
- `uniq.tsv` должен быть построен из того же mkv; иначе id разъедутся.
- `translation.tsv` нельзя перегенерировать после ручных правок без нужды.
- Шрифты без кириллицы: не подставлять молча, а искать/строить.
- Длинные строки: не ломать смысл ради вёрстки.
- `check_gender.py` — эвристика: цитаты, молитвы и чужие слова могут давать
  ложные срабатывания; проверять вручную.
- `check_length.py` учитывает авторазбивку build_ru; он не требует сокращать
  всё, что шире 640 px в исходной строке.
