# Сборка ASS — эпизод 01

## Входные файлы

| Файл | Откуда |
|---|---|
| `full.ass` | `../../../scripts/prepare_source.py` (из mkv) |
| `src.tsv`, `uniq.tsv` | `prepare_source.py` |
| `ru1.tsv`, `ru2.tsv`, `ru3.tsv` | перевод (хранятся в git) |
| `soft.tsv` | мягкие варианты для all-ages (хранятся в git) |
| `../../../materials/fonts/*.ttf` | `../../../scripts/fetch_fonts.sh` + локальная сборка |

`full.ass`, `src.tsv`, `uniq.tsv`, `rus_18.ass`, `rus_all.ass` в git не хранятся:
они восстанавливаются из mkv и TSV перевода.

## Сборка

`../translation.tsv` — единый источник для переводчика и редактора.

```bash
# после правок translation.tsv
python apply_translation.py   # translation.tsv -> ru1/2/3.tsv + soft.tsv

python build_ru.py            # rus_18.ass
python build_ru.py --all      # rus_all.ass

python build_dialogue_list.py # ../dialogue-list.tsv из translation.tsv
```

`build_table.py` — только первичная инициализация `translation.tsv`
из `ru*.tsv` и `dialogue-list.tsv`. После ручных правок его не запускать:
он перезапишет таблицу.

`build_ru.py` читает `uniq.tsv` и `ru*.tsv`, собирает ASS с PT Sans, Neucha,
Paper Johnny Eins RU, Pacifico, Marck Script и Yeseva One. Для 18+ и all-ages
используется один и тот же код; во втором случае подставляются строки из `soft.tsv`.

## Шрифты

`make_font.py` — прототип сборки кириллической версии Paper Johnny Eins.
Требует оригинальный `Paper Johnny Eins.ttf` в `projects/bleach/materials/fonts/`
(в репозитории его нет). Результат — `PaperJohnnyEinsRU.ttf`, только для локального
использования.

## Проверка

- рендер кадров через ffmpeg — только для визуальной проверки;
- итоговый mkv собирается `mkvmerge` и проверяется воспроизведением в mpv;
- ffmpeg-муксинг ASS использовать нельзя: libass перестаёт читать дорожку
  после первого события.
