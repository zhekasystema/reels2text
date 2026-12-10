<div align="center">

# 🎙 reels2text

**Превращает короткие видео в текст — на вашем компьютере, бесплатно, одной командой.**<br>
Скачивает звук рилса через `yt-dlp`, расшифровывает его Whisper'ом локально и сохраняет аккуратную заметку в Markdown.

[English](README.md) · **Русский**

</div>

---

## ✨ Что умеет

- 📥 Принимает ссылку (или список ссылок) на рилс Instagram или любое видео, которое открывает `yt-dlp`
- 🔊 Скачивает **только звук**, без входа в аккаунт и без cookie
- 🧠 Расшифровывает **локально** через Whisper: ничего не уходит в сторонние сервисы, ключи не нужны
- 📝 Сохраняет Markdown-файл на каждое видео: автор, ссылка, дата, подпись и расшифровка
- ⚡ На Apple Silicon использует `mlx-whisper` + `large-v3-turbo`: **рилс в 33 секунды — около 4 секунд** (примерно в 5 раз быстрее обычной модели `small` на процессоре, и точнее)
- 🌍 По умолчанию русский (`--lang ru`), любой язык Whisper — через `--lang`

## 🚀 Быстрый старт

```bash
git clone https://github.com/zhekasystema/reels2text.git
cd reels2text
brew install yt-dlp ffmpeg

# Быстрый вариант (Apple Silicon, рекомендуется)
python3 -m venv .venv-mlx && .venv-mlx/bin/pip install mlx-whisper
.venv-mlx/bin/hf download mlx-community/whisper-large-v3-turbo --local-dir models/turbo

# Запуск
python3 reels2text.py "https://www.instagram.com/p/XXXXXXXXXXX/"
```

Нет Apple Silicon? Пропустите быстрый вариант и поставьте обычный движок: `pip install openai-whisper`. Скрипт переключится на него сам.

## 🧰 Использование

```bash
python3 reels2text.py URL [URL ...]          # одна или несколько ссылок
python3 reels2text.py -f links.txt           # ссылки из файла, по одной в строке
python3 reels2text.py --clipboard            # ссылка(и) из буфера обмена (macOS)
./r2t                                        # то же самое, короткой командой
```

| Параметр | Что делает |
|---|---|
| `-o, --out DIR` | папка результата (по умолчанию `~/Documents/Reels-тексты`) |
| `--lang CODE` | язык речи, по умолчанию `ru` (например, `en`) |
| `--engine auto\|mlx\|whisper` | `auto` = быстрый mlx+turbo, если установлен, иначе `whisper` |
| `--model NAME` | модель для обычного движка `whisper` (`small`, `medium`, …) |
| `--proxy URL` | HTTP(S)-прокси для скачивания (или переменная `REELS2TEXT_PROXY`) |
| `--keep-audio` | не удалять скачанный mp3 |

Каждый запуск создаёт файлы `ГГГГ-ММ-ДД_автор_id.md` и `summary.json`.

### Пример результата

```markdown
# some_author

- Ссылка: https://www.instagram.com/p/XXXXXXXXXXX/
- Дата публикации: 2026-11-09
- Расшифровано: 2026-12-10

## Подпись
Напиши ГАЙД в комментариях, пришлю инструкцию в директ.

## Расшифровка
Какой-то гений сделал агента, чья задача — приводить тебе клиентов…
```

## ⚠️ Ограничения

- Работает только с публичными постами, которые `yt-dlp` скачивает без входа. Приватные посты и часть роликов недоступны.
- В некоторых странах Instagram закрыт: нужен VPN или `--proxy`.
- Whisper ошибается на именах и терминах, важные цитаты проверяйте.
- **Только для личного использования.** Соблюдайте правила сервиса и авторские права, не публикуйте чужой контент.

## 🤝 Спасибо

Построено на [yt-dlp](https://github.com/yt-dlp/yt-dlp), [OpenAI Whisper](https://github.com/openai/whisper), [mlx-whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper) и [ffmpeg](https://ffmpeg.org).

## 📄 Лицензия

[MIT](LICENSE) © zhekasystema · другие инструменты: [github.com/zhekasystema](https://github.com/zhekasystema) · [zhekasystema.ru](https://zhekasystema.ru)
