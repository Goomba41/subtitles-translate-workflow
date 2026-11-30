# Пайплайн

## 1. Подготовка

```bash
cd projects/bleach
./scripts/fetch_fonts.sh
mkdir -p episodes/NN/work
python scripts/prepare_source.py \
  --mkv "/path/to/episode.mkv" \
  --work episodes/NN/work
cp episodes/01/work/{apply_translation.py,build_table.py,build_dialogue_list.py,build_ru.py} \
   episodes/NN/work/
```

Шрифты лежат в `materials/fonts/`; пути в `build_ru.py` относительные и
сохраняются на той же глубине.

`prepare_source.py` извлекает `full.ass`, `dub.ass`, `src.tsv`, `uniq.tsv`.
Идентификаторы `uniq.tsv` должны совпадать с `translation.tsv`.

## 2. Разметка

```bash
cd episodes/NN/work
# spotter пишет ../dialogue-list.tsv и ../scenes.md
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
- Проверять именно воспроизведение, а не только рендер ffmpeg.
- Проверить вложения: только используемые шрифты + `cover.png`.

## 7. Обложка

`cover-designer` делает постер 16:9 по стилю проекта, читает языки из дорожек
и встраивает `cover.png` (без sidecar). Файл — `materials/covers/episode-NN.png`;
путь передаётся в `mux_episode.sh` пятым аргументом. Обложки других серий
не перезаписываются.

## Подводные камни

- ffmpeg-муксинг ASS: после первого события libass может перестать читать дорожку.
- `uniq.tsv` должен быть построен из того же mkv; иначе id разъедутся.
- `translation.tsv` нельзя перегенерировать после ручных правок без нужды.
- Шрифты без кириллицы: не подставлять молча, а искать/строить.
- Длинные строки: не ломать смысл ради вёрстки.
