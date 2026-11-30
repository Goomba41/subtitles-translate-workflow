# Сборка ASS — эпизод 02 (Starter)

## Входные файлы

| Файл | Откуда |
|---|---|
| `full.ass` | `../../../scripts/prepare_source.py` (из mkv) |
| `dub.ass` | `prepare_source.py` |
| `src.tsv`, `uniq.tsv` | `prepare_source.py` |
| `../translation.tsv` | перевод (единый источник) |
| `ru1.tsv`, `ru2.tsv`, `ru3.tsv`, `soft.tsv` | `apply_translation.py` |
| `../../../materials/fonts/*.ttf` | `../../../scripts/fetch_fonts.sh` + локальная сборка |

`full.ass`, `src.tsv`, `uniq.tsv`, `rus_18.ass`, `rus_all.ass` в git не хранятся.

## Сборка

```bash
# после правок translation.tsv
python apply_translation.py   # translation.tsv -> ru1/2/3.tsv + soft.tsv

python build_ru.py            # 18+ (в эп. 02 мата нет — одна дорожка)
python build_ru.py --all      # all ages
```

`build_table.py` — только первичная инициализация `translation.tsv`.
После ручных правок не запускать: он перезапишет таблицу.

`check_translation.py` — проверка полноты: все id, пустые `ru`, ASS-теги,
перевод ромадзи, отсутствующие speaker.

`check_dialogue.py` — проверка структуры `dialogue-list.tsv`: пол, сдвиги
колонок, пустые `register`/`ru`.

`make_cover.py` — сборка обложки эп. 02 (1920×1080) в стиле эп. 01.

`dialogue-list.tsv` создаёт разметчик; это итоговый источник разметки.
Автогенератор из `skeleton.tsv` не хранится, чтобы случайно не перезаписать
ручные правки говорящих.

## Особенности эп. 02

- Карточки профиля и вывесок `Wholes/Hollows` в серии нет.
- Стих (`Poem`, id 529) — одна строка с inline-тегом `\alpha`; `build_ru.py`
  сохраняет тег и подставляет перевод.
- Эндинг: английские строки в дорожке Romanji дублируются русским переводом
  снизу (как в эп. 01).
- Шрифты: `PT Sans` (диалоги), `Paper Johnny Eins RU` (опенинг),
  `Caveat` (эндинг), `Arnova ITC RU` (стих).

## Проверка

- рендер кадров через mpv — только для визуальной проверки;
- итоговый mkv собирается `mkvmerge` и проверяется воспроизведением;
- ffmpeg-муксинг ASS не использовать.

## Финальная сборка

```bash
EP="/path/to/02 - Starter"
MKVMERGE=/tmp/opencode/bin/mkvmerge RUS18_LABEL="Russian [16+/18+]" \
  ./scripts/mux_episode.sh "$EP/02 - Starter.mkv" \
  episodes/02/work/rus_18.ass episodes/02/work/rus_all.ass \
  "$EP/02 - Starter.rus.v1.mkv" materials/covers/episode-02.png
```

В mkv попадают только используемые шрифты (PT Sans, Paper Johnny Eins RU,
Caveat, Arnova ITC RU) и `cover.png`.
