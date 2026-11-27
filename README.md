# Subtitles Translate Workflow

Рабочее пространство для агентов, скиллов и проектов перевода субтитров.
Первый проект — русские субтитры «Concentrated Bleach».

Здесь лежат:
- описания агентов и скиллов;
- проекты, над которыми они работают;
- общие правила, глоссарии и решения, чтобы агент, запущенный с нуля, мог продолжить работу.

## Структура

```
agents/                 # описания агентов (разметчик, переводчик, редактор, титровщик, шрифтовик)
skills/                 # скиллы OpenCode
projects/
  bleach/               # проект перевода Concentrated Bleach
    README.md           # обзор проекта
    style-guide.md      # правила языка и оформления
    glossary.tsv        # термины и имена
    characters.md       # голоса персонажей и хронология
    decisions.md        # журнал решений
    fonts.md            # карта шрифтов и реестр
    scripts/            # общие скрипты проекта
    episodes/
      01/
        translation.tsv     # перевод (EN → RU), регистр, speaker/addressee
        dialogue-list.tsv   # диалоговый лист для разметчика
        scenes.md           # сцены и флаги
        changes.md          # редакторские правки
        dub-notes.md        # сравнение дорожек и whisper
        work/               # сборка ASS: входные TSV и скрипты
```

## Быстрый старт (Bleach, эпизод 01)

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt

cd projects/bleach
./scripts/fetch_fonts.sh                 # бесплатные шрифты (OFL)
python scripts/prepare_source.py \
  --mkv "/path/to/01 - Death and Strawberry.mkv" \
  --work episodes/01/work

cd episodes/01/work
python build_table.py
python build_dialogue_list.py
python build_ru.py
python build_ru.py --all
```

Сборка mkv — только `mkvmerge` (MKVToolNix), не ffmpeg: ffmpeg ломает ASS-дорожку для libass. Если `mkvmerge` не в PATH, задайте `MKVMERGE=/path/to/mkvmerge`.

```bash
cd projects/bleach
./scripts/mux_episode.sh \
  "/path/to/01 - Death and Strawberry.mkv" \
  episodes/01/work/rus_18.ass \
  episodes/01/work/rus_all.ass \
  "/path/to/01 - Death and Strawberry.rus.mkv"
```

## Что не хранится в репозитории

Репозиторий намеренно содержит только то, что нужно для работы. Не хранятся:

- видео и аудио (`*.mkv`, `*.mp4`, `*.wav`);
- извлечённые субтитры и сгенерированные ASS;
- картинки и превью (`*.png`, `*.jpg`);
- бинарники шрифтов — их скачивает `fetch_fonts.sh`, а кастомный шрифт собирается локально;
- `src.tsv` и `uniq.tsv` — они заново строятся из mkv скриптом `prepare_source.py`;
- `.venv`, `__pycache__`, AppImage и распакованные инструменты.

Причина: медиа и производные файлы большие, часто защищены авторским правом и не нужны агенту для понимания проекта. Для воспроизводимости достаточно скриптов и исходных TSV перевода.

## Remote-репозитории

Настроены два remote:

- `origin` — GitHub: `git@github.com:Goomba41/subtitles-translate-workflow.git`
- `gitlab` — GitLab (зеркало): `git@gitlab.com:anton-borodavkin/subtitles-translate-workflow.git`

```bash
git push -u origin main
git push -u gitlab main
```

Для синхронизации:

```bash
./sync-remotes.sh
```

## Соглашения

- Общие материалы проекта — в корне `projects/bleach/`.
- Материалы конкретной серии — в `projects/bleach/episodes/NN/`.
- Рабочие входные файлы и скрипты сборки — в `episodes/NN/work/`.
- Спорные решения фиксируются в `decisions.md`, а не «в голове».
- Секреты, токены и пути к личным файлам в репозиторий не попадают.
