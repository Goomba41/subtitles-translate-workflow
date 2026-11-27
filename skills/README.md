# Скиллы

Скиллы OpenCode. Установлены в `~/.config/opencode/skills/` символическими ссылками на этот каталог.

## Готовые скиллы

| Скилл | Файл | Назначение |
|---|---|---|
| **translate-subs** | `translate-subs/SKILL.md` | полный пайплайн: разметка → перевод → редактура → вёрстка → mux → отчёт |
| **font-builder** | `font-builder/SKILL.md` | добавление кириллицы в шрифт с переиспользованием латиницы |

## Что учитывает translate-subs

- источник — полная английская дорожка; дубляж и другие языки — для регистра;
- три версии: all ages, 16+, 18+; если мата нет, 18+ = 16+ (одна дорожка);
- `register` + `ru_soft` + `ru_profane`;
- пол говорящего и адресата;
- одновременная речь — стиль `Overlap`;
- mkv только через `mkvmerge`, проверка — воспроизведением в mpv;
- отчёт с оговорками и списком «требует вашего решения».

## Установка

```bash
mkdir -p ~/.config/opencode/skills
for s in translate-subs font-builder; do
  ln -sfn "$PWD/skills/$s" ~/.config/opencode/skills/$s
done
```
