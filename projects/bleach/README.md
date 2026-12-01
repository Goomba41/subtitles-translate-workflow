# Concentrated Bleach — русские субтитры

Проект перевода фан-эдита «Concentrated Bleach» на русский язык.

## Структура

Общие материалы — в корне проекта, материалы серии — в `episodes/NN/`.

- `style-guide.md` — правила языка, регистра, оформления.
- `glossary.tsv` — термины и имена.
- `characters.md` — голоса персонажей и хронология (append-only).
- `decisions.md` — журнал решений.
- `fonts.md` — карта шрифтов, реестр и процедура подбора.
- `scripts/` — общие скрипты:
  - `prepare_source.py` — извлекает полную английскую дорожку и строит `src.tsv` / `uniq.tsv`;
  - `build_dialogue_skeleton.py` — скелет `dialogue-list` из `full.ass` + `uniq.tsv`;
  - `merge_dialogue_parts.py` — склейка `dialogue-list.part*.tsv`;
  - `check_translation.py`, `check_dialogue.py`, `check_gender.py`, `check_length.py` — проверки;
  - `contact_sheet.sh` — сетка кадров для визуальной проверки;
  - `make_cover.py` — обложка эпизода по параметрам;
  - `make_shantell_instances.py` — сборка Bold/Light из variable-шрифта;
  - `fetch_fonts.sh` — скачивает свободные шрифты;
  - `mux_episode.sh` — собирает mkv через `mkvmerge`.
- `materials/fonts/` — локальные бинарники шрифтов (не в git; скачиваются/собираются).
- `episodes/01/` — пилот:
  - `translation.tsv` — таблица перевода (EN → RU, регистр, speaker/addressee);
  - `dialogue-list.tsv` — диалоговый лист для разметчика;
  - `scenes.md` — сцены и флаги;
  - `changes.md` — редакторские правки;
  - `dub-notes.md` — сравнение дорожек и whisper;
  - `work/` — входные TSV и скрипты сборки ASS (см. `work/README.md`).
- `episodes/02/` — «Starter» / «Начало»: те же артефакты плюс
  `translation-brief.md`, `context-pack.md`, `state.md`; сборка —
  `02 - Starter.rus.v1.mkv`.
- `translation-memory.tsv` — OP/ED и точные повторы для переиспользования.

## Быстрый старт

```bash
# из корня репозитория
python3 -m venv .venv && . .venv/bin/activate
pip install -r requirements.txt

cd projects/bleach
./scripts/fetch_fonts.sh
python scripts/make_shantell_instances.py \
  --variable materials/fonts/ShantellSans-Variable.ttf \
  --out-dir materials/fonts
python scripts/prepare_source.py \
  --mkv "/path/to/01 - Death and Strawberry.mkv" \
  --work episodes/01/work

cd episodes/01/work
python ../../../scripts/build_dialogue_skeleton.py \
  --full full.ass --uniq uniq.tsv --out skeleton.tsv
python build_table.py
python build_ru.py
python build_ru.py --all
```

Сборка mkv — только `mkvmerge`, проверка — воспроизведением в mpv:

```bash
cd projects/bleach
./scripts/mux_episode.sh \
  "/path/to/01 - Death and Strawberry.mkv" \
  episodes/01/work/rus_18.ass \
  episodes/01/work/rus_all.ass \
  "/path/to/01 - Death and Strawberry.rus.mkv" \
  materials/covers/episode-01.png
```

## Что не хранится

Медиа, извлечённые субтитры, ASS, превью и бинарники шрифтов в репозиторий не попадают.
`prepare_source.py` восстанавливает `full.ass`, `src.tsv` и `uniq.tsv`;
`fetch_fonts.sh` — свободные шрифты; кастомный `PaperJohnnyEinsRU.ttf`
собирается локально из оригинала.

## Статус

- Пилот (эп. 01): перевод и редактура сделаны; актуальная сборка — `01 - Death and Strawberry.rus.mkv`; предыдущая — `.rus.v9.mkv` (18+ по умолчанию + all-ages; кастомный шрифт для опенинга).
- Эп. 02 «Starter»: перевод и редактура сделаны; сборка — `02 - Starter.rus.v1.mkv`
  (`Russian [16+/18+]` по умолчанию + all-ages; обложка `materials/covers/episode-02.png`).
- Эп. 03 «Розовощёкий попугай»: перевод и редактура сделаны; сборка —
  `03 - The Pink-Cheeked Cockatiel.rus.mkv`; вывески — Shantell Sans Light/Bold,
  обложка — `materials/covers/episode-03.png`.
- Шрифтовая карта: см. `fonts.md`; `Paper Johnny Eins RU` — итерация 8 (геометрия, апроши, «рука» оригинала), `Arnova ITC RU` — вступление и стих; эндинг — `Caveat`; вывески — `Shantell Sans`; опенинг — `Paper Johnny Eins RU` для латиницы и русского. Всё это в актуальной сборке.
- Отдельные агенты: разметчик, переводчик, редактор, титровщик, дизайнер шрифтов.

## Принципы

- Смысл и интонация важнее буквы.
- Современный разговорный русский без архаизмов и модного сленга.
- Сила оригинала сохраняется; мат — только если он есть в оригинале.
- Спорное — вопрос пользователю, а не молчаливое решение.
