---
name: Translate Subs
description: Полный пайплайн перевода субтитров в mkv — разметка, перевод, редактура, вёрстка, mux и отчёт с оговорками. Использовать, когда просят перевести серию, сделать русскую дорожку, обновить субтитры, собрать mkv с переводом или продолжить проект перевода.
---

# Translate Subs

Пайплайн для перевода субтитров с английской дорожки на русский.

## Когда использовать

- «переведи серию», «сделай русские субтитры», «собери mkv с переводом»;
- «продолжи проект», «следующая серия»;
- «поправь перевод», «пересобери с новыми шрифтами».

Проект живёт в `projects/<name>/` (для Bleach — `projects/bleach/`).
Перед работой прочитай общие документы проекта:

- `style-guide.md`
- `glossary.tsv`
- `characters.md`
- `decisions.md`
- `fonts.md`

## Оркестрация

Главная сессия — **оркестратор**. Она читает этот скилл, общается с
пользователем и запускает специалистов через `subagent`:

`spotter` → `translator` → `editor` → `titler` → `font-designer` /
`cover-designer`.

Отдельный агент-оркестратор не нужен: он потеряет прямой диалог, approvals
и возможность задавать вопросы. Если нужен переиспользуемый оркестратор —
это primary-агент с правом спавнить субагентов, но по умолчанию оркестрирует
главная сессия.

### Экономия контекста

Качество важнее экономии, но повторное чтение всего — главный расход.

- Перед этапом создай `episodes/NN/context-pack.md` и `state.md` по шаблонам
  `references/context-pack-template.md` и `references/state-template.md`.
- Субагент читает context-pack + только свой срез; полные документы —
  для конкретного вопроса.
- Механические проверки — `scripts/check_translation.py`,
  `check_dialogue.py`, `check_gender.py`, `check_length.py`.
- Скелет диалога — `scripts/build_dialogue_skeleton.py`.
- Кадры — `scripts/contact_sheet.sh` (одна картинка на 4–9 кадров).
- Обложка — `scripts/make_cover.py` с параметрами.
- Детали — в `episodes/NN/report-<stage>.md`, в чат — 5–10 строк.
- Translation memory — `translation-memory.tsv` для OP/ED и повторяющихся
  строк; применять только к точным совпадениям.
- Бюджет шрифтовика: 2 итерации перерисовки, потом альтернатива.
- Лимиты шагов: spotter 45, translator 50, editor 45, titler 45,
  cover 20, font 60. При приближении к лимиту сначала записать артефакты.

### Старт новой серии

1. Открыть чат в `~/Videos/subtitles-translate-workflow`.
2. Загрузить скилл `translate-subs`.
3. Сказать: «Полный цикл для эпизода NN, файл …; работай оркестратором,
   спрашивай на спорных местах, в конце отчёт с оговорками».

```bash
cd projects/<project>
python scripts/prepare_source.py --mkv "/path/to/NN.mkv" --work episodes/NN/work
cp episodes/01/work/{apply_translation.py,build_table.py,build_ru.py} episodes/NN/work/
cp ../../skills/translate-subs/references/context-pack-template.md episodes/NN/context-pack.md
cp ../../skills/translate-subs/references/state-template.md episodes/NN/state.md
```

`build_ru.py` хранит пути к шрифтам (`materials/fonts`) и стили; на новой
глубине каталогов они те же. Проверить `SRC`, `OUT`, `ROLE` и стили.

## Этапы

0. **Префлайт.** Проверить mkv, дорожки, эпизод, наличие исходников.
1. **Разметчик** (`spotter`): `dialogue-list.tsv` + `scenes.md`.
2. **Переводчик** (`translator`): `translation.tsv`.
3. **Редактор** (`editor`): правки + `changes.md`.
4. **Титровщик** (`titler`): ASS, шрифты, mkv, проверка в mpv.
5. **Обложка** (`cover-designer`): постер 16:9, `cover.png` в mkv.
6. **Приёмка**: пользователь смотрит и присылает замечания одним сообщением.

Каждый этап отдаёт артефакт, а не пересказ. Подробности — в `references/agents.md`
и `references/pipeline.md`.

## Вопросы пользователю

Спрашивай, если:

- новый термин, имя или прозвище;
- шутка/каламбур не переводится один-в-один;
- неясно, кто говорит или кому адресована реплика;
- строка не влезает и нужно выбрать: сократить, уменьшить или оставить;
- нужен шрифт без кириллицы;
- нет ожидаемой дорожки, шрифта или аудио;
- любое необратимое действие.

Формат: 2–4 варианта, рекомендуемый первым, коротко о последствиях.
Не спрашивай построчно — собирай и задавай пачкой. Если пользователь
недоступен — применяй рекомендованный вариант и выноси его в «Оговорки».

## Версии

- **All ages** — мягкая лексика (`ru_soft`).
- **16+** — крепкая, без мата (`ru`).
- **18+** — мат только там, где он подтверждён в оригинале (`ru_profane`).
- Если `ru_profane` пуст, 18+ = 16+: одна дорожка `Russian [16+/18+]`.
- Если версии различаются, 18+ — default.

## Отчёт

Итоговый шаблон — `references/report.md`. Даже если оговорок нет,
пиши «оговорок нет». В конце — список «требует вашего решения».

Промежуточные отчёты субагентов — `references/stage-report-template.md`:
детали в `episodes/NN/report-<stage>.md`, в чат 5–10 строк.

## Ссылки

- `references/agents.md` — роли и передачи.
- `references/pipeline.md` — команды, скрипты, подводные камни.
- `references/report.md` — шаблон итогового отчёта.
- `references/stage-report-template.md` — короткий отчёт этапа.
- `references/context-pack-template.md` — компактный контекст эпизода.
- `references/state-template.md` — состояние пайплайна.
- `references/fonts.md` — шрифты и подбор.
