# reels2text

Скачивает звук Instagram-рилсов и расшифровывает его **локально** (Whisper). Без платных API, без входа в аккаунт, без cookie.

## Установка
```bash
brew install yt-dlp ffmpeg
pip install openai-whisper
```

## Использование
```bash
python3 reels2text.py https://www.instagram.com/p/XXXX/
python3 reels2text.py -f links.txt -o out --model small --lang ru
python3 reels2text.py URL --proxy http://user:pass@host:3128   # либо REELS2TEXT_PROXY
```
Результат: `out/<id>.txt` для каждого ролика и `out/summary.json`. Звук после расшифровки удаляется (`--keep-audio`, чтобы оставить).

## Быстрая расшифровка на Apple Silicon (рекомендуется)
`turbo` на `mlx-whisper` в ~5 раз быстрее и точнее `small` на CPU (33 с звука: 4,4 с против 21,5 с).
```bash
python3 -m venv .venv-mlx && .venv-mlx/bin/pip install mlx-whisper
.venv-mlx/bin/hf download mlx-community/whisper-large-v3-turbo --local-dir models/turbo
```
Если эта установка есть рядом со скриптом, он использует её сам (`--engine auto`); иначе берёт обычный `whisper`.

## Быстрый запуск на Mac
Скопируй ссылку на рилс (или несколько, по одной на строке) и запусти:
```bash
./r2t
```
Файл `.md` с автором, ссылкой, подписью и расшифровкой появится в `~/Documents/Reels-тексты`.
Чтобы запускать из любой папки как `r2t`, добавь в `~/.zshrc`: `alias r2t='/путь/к/reels2text/r2t'`.

## Ограничения
- Работает только с публичными постами, которые отдаёт `yt-dlp` без входа. Приватные и часть роликов недоступны.
- Из некоторых регионов Instagram закрыт: нужен прокси/VPN.
- Только для личного использования: соблюдайте правила сервиса и авторские права авторов роликов.

## Лицензия
MIT
