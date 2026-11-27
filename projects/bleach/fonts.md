# Шрифты

## Инвентаризация эпизода 01

| Роль | Оригинал | Использование | Кириллица | Характер | Статус |
|---|---|---|---|---|---|
| Диалоги, мысли, заметки | Qlassik Bold | ~600 | нет | гуманистический sans, мягкий | заменён на PT Sans Bold (утверждено) |
| Вывески (Wholes/Hollows) | International Playboy | 464 | нет | игривый рукописный, «маркер» | подбор |
| Карточка Ичиго | FOT-Greco Std DB Strp | 90 | **есть** | узкий serif с разрядкой | оставить оригинал |
| Опенинг | Paper Johnny Eins | 48 | нет | плотный display с надрезами | подбор для русского; ромадзи — оригинал |
| Эндинг | olivier | 18 | нет | рукописный кистевой | подбор для русского; ромадзи — оригинал |
| Вступление | ArnovaITC TT | 9 | нет | кистевой курсив | подбор |
| «SOUL REAPER» | Subway Novella | 5 | нет | трафаретный serif | подбор |
| Стих | A-OTF Kaisho MCBK1 Pro | 2 | нет | японская каллиграфия | подбор |
| Не используются | Outfit Medium, Comic Sans, Georgia | 0 | Outfit — нет; остальные — да | — | резерв |

## Правила

1. Если у оригинала есть кириллица — используем оригинал (пример: FOT-Greco).
2. Если нет — подбираем 3 варианта: бесплатный (OFL), платный, альтернативный.
3. Проверяем: А–я, Ё, пунктуация, нужные веса, читаемость на 768×576.
4. Тестируем **на реальном кадре** с реальными обводками/свечением, а не на белом фоне.
5. Платные шрифты: для личного просмотра можно; для раздачи проверять право встраивания.
6. Новый шрифт без записи в карте — повод запустить процедуру подбора и спросить пользователя.
7. Никогда не подставляем молча.

## Процедура подбора

1. Собрать список шрифтов: стили + `\fn` + частота.
2. Проверить кириллицу (fontTools: 0x410–0x44F + 0x451).
3. Классифицировать: serif/sans, вес, ширина, контраст, x-height, окончания, наклон, текстура.
4. Поиск: Google Fonts (Cyrillic), Fontshare, Adobe Fonts, MyFonts, ParaType, TypeType, Klim, Grilli, Future Fonts.
5. Шортлист 3 варианта.
6. Сравнительный лист на реальных кадрах.
7. Вопрос пользователю; выбор фиксируется здесь.
8. Запись: роль → оригинал → выбранный → fallback → лицензия → можно ли встраивать.

## Реестр (v3, 27.11.2026)

Статус `trial` — применён, но можно заменить после сравнения. `locked` — утверждён.

| Роль | Оригинал | Сейчас | Статус | Альтернативы |
|---|---|---|---|---|
| Диалоги | Qlassik Bold | PT Sans Bold | locked | Commissioner, Nunito Sans |
| Вывески | International Playboy | Neucha | trial | Pangolin, Underdog |
| Карточка | FOT-Greco | PT Sans 18 | fallback | FOT-Greco (не помещается), PT Serif 18–19 |
| Опенинг | Paper Johnny Eins | Paper Johnny Eins RU (custom) | trial | Unbounded 600, Russo One; платные TT Travels Next, Druk Wide |
| Эндинг | olivier | Pacifico | trial | Caveat, Marck Script |
| Вступление | ArnovaITC | Marck Script | trial | Bad Script, Caveat |
| SOUL REAPER | Subway Novella | Yeseva One | trial | Prata, Playfair Display SC |
| Стих | A-OTF Kaisho | Marck Script | trial | Lobster, Ruslan Display, Bad Script; платный Bickham Script Pro 3 |

### Ссылки

- PT Sans — https://fonts.google.com/specimen/PT+Sans
- Neucha — https://fonts.google.com/specimen/Neucha
- Pangolin — https://fonts.google.com/specimen/Pangolin
- Underdog — https://fonts.google.com/specimen/Underdog
- Unbounded — https://fonts.google.com/specimen/Unbounded
- Russo One — https://fonts.google.com/specimen/Russo+One
- Oswald — https://fonts.google.com/specimen/Oswald
- Pacifico — https://fonts.google.com/specimen/Pacifico
- Caveat — https://fonts.google.com/specimen/Caveat
- Marck Script — https://fonts.google.com/specimen/Marck+Script
- Bad Script — https://fonts.google.com/specimen/Bad+Script
- Yeseva One — https://fonts.google.com/specimen/Yeseva+One
- Prata — https://fonts.google.com/specimen/Prata
- Playfair Display SC — https://fonts.google.com/specimen/Playfair+Display+SC
- Lobster — https://fonts.google.com/specimen/Lobster
- Ruslan Display — https://fonts.google.com/specimen/Ruslan+Display

### Платные кандидаты

- **TT Travels Next** (TypeType) — широкий display с ink traps, кириллица. https://typetype.org/fonts/tt-travels-next/
- **Druk Wide** (Commercial Type) — кириллическая версия существует. https://commercialtype.com/catalog/druk/druk_wide
- **Bickham Script Pro 3** (Adobe) — полная кириллица и греческий, формальная каллиграфия. https://fonts.adobe.com/fonts/bickham-script и https://www.fontspring.com/fonts/adobe/bickham-script-pro-3

### Что проверено и отброшено

- **Kaushan Script**, **Caveat Brush**, **Bebas Neue** — нет кириллицы.
- **Poetica** (Adobe) — только латиница, для русского не подходит.
- **Zhikharev** — кириллическая каллиграфия, но продажи прекращены.
- **FOT-Greco** — кириллица есть, но шрифт слишком широкий для карточки: длинная строка при 14 px занимает 445 px при доступных ~328 px. Поэтому карточка набрана PT Sans 18 (319 px).

### Где искать дальше

- MyFonts, тег «Cyrillic script»: https://www.myfonts.com/pages/tags/cyrillic%20script-fonts/
- Adobe Fonts, раздел Calligraphy: https://fonts.adobe.com/discovery/calligraphy-fonts
- TypeType: https://typetype.org/
- ParaType: https://www.paratype.ru/
- Fontspring: https://www.fontspring.com/
- 1001fonts, кириллица: https://www.1001fonts.com/cyrillic-fonts.html

### Как добавить шрифт в реестр

1. Проверить кириллицу (А–я, Ё) и пунктуацию.
2. Посмотреть, как он ведёт себя на 768×576 с обводкой/свечением.
3. Добавить строку в таблицу: роль, оригинал, кандидат, лицензия, ссылка, статус.
4. Сравнить на реальном кадре и заменить.

## Кастомный шрифт: Paper Johnny Eins RU

- Основа: **Paper Johnny Eins** (Stefanie Koerner, 2006–2008). Латинские глифы не изменялись.
- Добавлено: **А–Я, а–я, Ё/ё** — 66 глифов, cmap, метрики.
- Файл: `episodes/01/work/fonts/PaperJohnnyEinsRU.ttf`.
- Сборщик: `episodes/01/work/make_font.py`.
- Семейство: `Paper Johnny Eins RU`; оригинал остаётся для ромадзи.
- Статус: **trial**. Используется для русского текста опенинга.
- Лицензия: в исходном шрифте нет явной лицензии; это производная версия **только для локального использования**. Не распространять шрифт и mkv с ним.
- Оговорки: кириллица получилась более «квадратной», чем латиница; редкие глифы (Э, б, Д, Ж, Ю) требуют доработки. На 28–32 px читается.

### Будущий агент-шрифтовик

Задача агента: если нужного шрифта нет, построить кириллицу по оригиналу.

1. Снять метрики: UPM, cap/x-height, ширина штриха, кернинг.
2. Составить карту «латиница → кириллица»: прямые копии, композиты, уникальные глифы.
3. Собрать глифы через fontTools/pathops, не трогая латиницу.
4. Отрендерить алфавит и реальные строки, сравнить с латиницей.
5. Показать пользователю превью и список оговорок.
6. Итерировать до приемлемого вида; зафиксировать шрифт в реестре.

### Paper Johnny Eins RU — итерация 2 (v5)

- Исправлен баг `Path.transform`: он возвращает новый путь, а не меняет исходный.
  Из-за этого `в`, `з`, `э`, `ю`, `я` и диакритика оставались в верхнем регистре
  или без сдвига. Теперь регистр и позиции корректны.
- `Л`/`л`: устранён разрыв между наклонной стойкой и верхней планкой.
- `Э`/`э`: перерисованы как правая стойка + три планки; больше не похожи на `E`/`J`.
- `б`: крючок уменьшен и выступает влево.
- Проверены пары «Аа … Яя» и реальные строки; сборка — v5.
- Остаётся: кириллица всё ещё более «квадратная», чем латиница;
  `Ъ`/`Ь` похожи; надрезы латиницы пока не перенесены.
- Превью: `fonts/paper-johnny-preview.png` (локально, не в git).

### Paper Johnny Eins RU — итерация 3 (превью)

- Причина «вырезов»: у контуров было разное направление обхода, и `pathops.union`
  с `fix_winding=True` вычитал пересечения. Теперь перед объединением каждый
  контур нормализуется по направлению; пересечения складываются, счётчики
  (дырки) сохраняются.
- Перерисованы: `Б/б`, `Д/д`, `Ж/ж`, `И/и`, `Й/й`, `Л/л`, `У/у`, `Ф/ф`,
  `Ь/ь`, `Ъ/ъ`, `Ы/ы`, `Ю/ю`, `Я/я`.
- `б` получил наклонный хвост; `У/у` — собственные плечи, хвост и опора;
  `Ф/Ю/Ь/Ъ` — чистые счётчики без заливки.
- Проверены пары «Аа … Яя» и реальные строки. Видео пока не пересобиралось.
- Превью: `fonts/paper-johnny-preview.png`.

### Paper Johnny Eins RU — итерация 4 (превью)

- `Ж/ж`: одна центральная стойка + диагонали, как в эталоне (было две крайние).
- `Т/т`: нижний регистр — маленькая `T` (планка + центральная стойка), больше не `п`.
- `У/у`: хвост изогнут влево (квадратичная кривая), ближе к эталону.
- `Ф/ф`: стойка сужена и отцентрована — появились оба счётчика.
- `Ь/ь, Ъ/ъ, Ы/ы`: чаша взята от `b`, а не от `o`; `ь` — стойка + чаша, `ъ` — с планкой.
- `б`: крючок-флажок соединён со стойкой.
- `Э/э`: явная зеркальная `E` с правой стойкой и тремя планками.
- `Д/д`: нижняя планка и ножки выровнены, низ прямой.
- Проверены пары и реальные строки. Видео не пересобиралось.
