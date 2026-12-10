<div align="center">

# 🎙 reels2text

**Turn short videos into text — locally, for free, in one command.**<br>
Downloads the audio of a reel with `yt-dlp`, transcribes it with Whisper on your own machine, and saves a clean Markdown note.

**English** · [Русский](README.ru.md)

</div>

---

## ✨ What it does

- 📥 Takes a link (or a list of links) to an Instagram reel or any video `yt-dlp` can open
- 🔊 Downloads **audio only**, no login and no cookies
- 🧠 Transcribes **locally** with Whisper — nothing is sent to any service, no API keys
- 📝 Saves a Markdown file per video: author, link, date, caption and the transcript
- ⚡ On Apple Silicon uses `mlx-whisper` + `large-v3-turbo`: **a 33‑second reel takes ~4 s** (≈5× faster than the plain CPU `small` model, and more accurate)
- 🌍 Works for Russian by default (`--lang ru`), any Whisper language via `--lang`

## 🚀 Quick start

```bash
git clone https://github.com/zhekasystema/reels2text.git
cd reels2text
brew install yt-dlp ffmpeg

# Fast path (Apple Silicon, recommended)
python3 -m venv .venv-mlx && .venv-mlx/bin/pip install mlx-whisper
.venv-mlx/bin/hf download mlx-community/whisper-large-v3-turbo --local-dir models/turbo

# Run it
python3 reels2text.py "https://www.instagram.com/p/XXXXXXXXXXX/"
```

No Apple Silicon? Skip the fast path and install the standard engine instead: `pip install openai-whisper` — the script falls back to it automatically.

## 🧰 Usage

```bash
python3 reels2text.py URL [URL ...]          # one or more links
python3 reels2text.py -f links.txt           # links from a file, one per line
python3 reels2text.py --clipboard            # link(s) from the clipboard (macOS)
./r2t                                        # same, as a short command
```

| Option | Meaning |
|---|---|
| `-o, --out DIR` | output folder (default `~/Documents/Reels-тексты`) |
| `--lang CODE` | spoken language, default `ru` (e.g. `en`) |
| `--engine auto\|mlx\|whisper` | `auto` = fast mlx+turbo if installed, otherwise `whisper` |
| `--model NAME` | model for the plain `whisper` engine (`small`, `medium`, …) |
| `--proxy URL` | HTTP(S) proxy for downloading (or env `REELS2TEXT_PROXY`) |
| `--keep-audio` | keep the downloaded mp3 |

Each run writes `YYYY-MM-DD_author_id.md` files and a `summary.json`.

### Example output

```markdown
# some_author

- Link: https://www.instagram.com/p/XXXXXXXXXXX/
- Published: 2026-11-09
- Transcribed: 2026-12-10

## Caption
Comment "GUIDE" and I'll send you the instructions.

## Transcript
Someone built an agent whose only job is to bring you clients…
```

## ⚠️ Limitations

- Only public posts that `yt-dlp` can fetch without logging in. Private posts and some videos are not available.
- In some countries Instagram is blocked: use a VPN or `--proxy`.
- Whisper makes mistakes on names and technical terms — check important quotes.
- **For personal use.** Respect the platform's terms of service and the authors' copyright; don't republish other people's content.

## 🤝 Credits

Built on [yt-dlp](https://github.com/yt-dlp/yt-dlp), [OpenAI Whisper](https://github.com/openai/whisper), [mlx-whisper](https://github.com/ml-explore/mlx-examples/tree/main/whisper) and [ffmpeg](https://ffmpeg.org).

## 📄 License

[MIT](LICENSE) © zhekasystema · more tools: [github.com/zhekasystema](https://github.com/zhekasystema) · [zhekasystema.ru](https://zhekasystema.ru)
