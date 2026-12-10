#!/usr/bin/env python3
"""reels2text: скачать звук Instagram-рилсов (и других видео, которые понимает yt-dlp) и расшифровать локально.

Примеры:
  reels2text.py --clipboard                                   # ссылка(и) из буфера обмена
  reels2text.py https://www.instagram.com/p/XXXX/
  reels2text.py -f links.txt -o out --model small --lang ru
  reels2text.py URL --proxy http://user:pass@host:3128      # через прокси (или переменная REELS2TEXT_PROXY)

Ничего не отправляется во внешние сервисы: расшифровка идёт локально (Whisper). Без cookie и входа.
Только для личного использования; соблюдайте правила сервиса и авторские права.
"""
import argparse, os, re, shutil, subprocess, sys, json, time

def short_id(url):
    m = re.search(r"/(?:p|reel|reels|tv)/([A-Za-z0-9_-]+)", url)
    return m.group(1) if m else re.sub(r"[^A-Za-z0-9_-]+", "_", url)[-40:]

def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)

def download_audio(url, workdir, proxy):
    sid = short_id(url)
    cmd = ["yt-dlp", "--no-cookies", "-x", "--audio-format", "mp3", "-o", os.path.join(workdir, sid + ".%(ext)s"), url]
    if proxy:
        cmd[1:1] = ["--proxy", proxy]
    r = run(cmd)
    path = os.path.join(workdir, sid + ".mp3")
    return (path if os.path.exists(path) else None), (r.stderr.strip().splitlines() or ["неизвестная ошибка"])[-1]

def fetch_meta(url, proxy):
    """Автор, подпись, дата (без скачивания видео). При сбое — пустые поля."""
    cmd = ["yt-dlp", "--no-cookies", "-s", "-q", "--print", "%(uploader)s\t%(upload_date)s\t%(description).500s", url]
    if proxy:
        cmd[1:1] = ["--proxy", proxy]
    r = run(cmd)
    line = (r.stdout.strip().splitlines() or [""])[0]
    parts = (line.split("\t") + ["", "", ""])[:3]
    return {"author": parts[0], "date": parts[1], "caption": parts[2]}

def write_markdown(txt_path, url, meta, outdir):
    sid = os.path.splitext(os.path.basename(txt_path))[0]
    author = re.sub(r"[^\w.-]+", "_", meta["author"]) or "noauthor"
    d = meta["date"]
    date = f"{d[:4]}-{d[4:6]}-{d[6:]}" if len(d) == 8 else time.strftime("%Y-%m-%d")
    md = os.path.join(outdir, f"{date}_{author}_{sid}.md")
    body = open(txt_path, encoding="utf-8").read().strip()
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# {meta['author'] or sid}\n\n- Ссылка: {url}\n- Дата публикации: {date}\n- Расшифровано: {time.strftime('%Y-%m-%d')}\n")
        if meta["caption"]:
            f.write(f"\n## Подпись\n{meta['caption']}\n")
        f.write(f"\n## Расшифровка\n{body}\n")
    os.remove(txt_path)
    return md

HERE = os.path.dirname(os.path.abspath(__file__))
MLX_BIN = os.path.join(HERE, ".venv-mlx", "bin", "mlx_whisper")
MLX_MODEL = os.path.join(HERE, "models", "turbo")

def engine_choice(engine):
    """auto: быстрый mlx-whisper (Apple Silicon) с локальной моделью turbo, если она установлена; иначе системный whisper."""
    has_mlx = os.path.exists(MLX_BIN) and os.path.exists(os.path.join(MLX_MODEL, "weights.safetensors"))
    if engine == "mlx" and not has_mlx:
        sys.exit("mlx-whisper или модель models/turbo не найдены (см. README)")
    return "mlx" if (engine == "mlx" or (engine == "auto" and has_mlx)) else "whisper"

def transcribe(mp3, outdir, model, lang, engine="auto"):
    if engine_choice(engine) == "mlx":
        cmd = [MLX_BIN, mp3, "--model", MLX_MODEL, "--language", lang, "--output-format", "txt", "--output-dir", outdir]
    else:
        cmd = ["whisper", mp3, "--language", lang, "--model", model, "--output_format", "txt",
               "--output_dir", outdir, "--fp16", "False"]
    run(cmd)
    txt = os.path.join(outdir, os.path.splitext(os.path.basename(mp3))[0] + ".txt")
    return txt if os.path.exists(txt) else None

def main():
    ap = argparse.ArgumentParser(description="Скачать звук рилсов и расшифровать локально (yt-dlp + Whisper).")
    ap.add_argument("urls", nargs="*", help="ссылки на рилсы/посты")
    ap.add_argument("-f", "--file", help="файл со ссылками (по одной в строке)")
    ap.add_argument("-o", "--out", default=os.path.expanduser("~/Documents/Reels-тексты"), help="папка результата (по умолчанию ~/Documents/Reels-тексты)")
    ap.add_argument("-c", "--clipboard", action="store_true", help="взять ссылки из буфера обмена (macOS, pbpaste)")
    ap.add_argument("--engine", choices=["auto", "mlx", "whisper"], default="auto", help="auto: быстрый mlx+turbo, если установлен, иначе whisper (по умолчанию auto)")
    ap.add_argument("--model", default="small", help="модель для режима whisper: tiny/base/small/medium (mlx всегда использует models/turbo)")
    ap.add_argument("--lang", default="ru", help="язык речи (по умолчанию ru)")
    ap.add_argument("--proxy", default=os.environ.get("REELS2TEXT_PROXY"), help="HTTP(S)-прокси для скачивания")
    ap.add_argument("--keep-audio", action="store_true", help="не удалять mp3 после расшифровки")
    a = ap.parse_args()
    urls = list(a.urls)
    if a.file:
        urls += [l.strip() for l in open(a.file, encoding="utf-8") if l.strip() and not l.startswith("#")]
    if a.clipboard:
        clip = run(["pbpaste"]).stdout
        urls += re.findall(r"https?://\S+", clip)
    if not urls:
        if a.clipboard:
            sys.exit("В буфере обмена нет ссылки. Скопируйте адрес рилса (https://www.instagram.com/...) и запустите снова.")
        ap.error("нужна хотя бы одна ссылка (или --clipboard)")
    need = ["yt-dlp", "ffmpeg"] + ([] if engine_choice(a.engine) == "mlx" else ["whisper"])
    for tool in need:
        if not shutil.which(tool):
            sys.exit(f"не найден {tool}: установите (brew install yt-dlp ffmpeg; pip install openai-whisper)")
    os.makedirs(a.out, exist_ok=True)
    audio_dir = os.path.join(a.out, "audio"); os.makedirs(audio_dir, exist_ok=True)
    results = []
    for u in urls:
        mp3, err = download_audio(u, audio_dir, a.proxy)
        if not mp3:
            print(f"FAIL  {u}  ({err[:120]})"); results.append({"url": u, "ok": False, "error": err}); continue
        txt = transcribe(mp3, a.out, a.model, a.lang, a.engine)
        if txt:
            md = write_markdown(txt, u, fetch_meta(u, a.proxy), a.out)
            print(f"OK    {u} -> {md}")
            results.append({"url": u, "ok": True, "text_file": md})
        else:
            print(f"FAIL  {u}  (расшифровка не удалась)"); results.append({"url": u, "ok": False, "error": "whisper"})
        if not a.keep_audio:
            os.remove(mp3)
        time.sleep(3)  # не частить к источнику
    if not a.keep_audio:
        shutil.rmtree(audio_dir, ignore_errors=True)
    json.dump(results, open(os.path.join(a.out, "summary.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    ok = sum(r["ok"] for r in results)
    print(f"Готово: {ok} из {len(results)}. Сводка: {os.path.join(a.out, 'summary.json')}")

if __name__ == "__main__":
    main()
