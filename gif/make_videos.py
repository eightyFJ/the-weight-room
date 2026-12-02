"""Record every working 3D scene as a video of one full 90-second day-night cycle (the whole story), for the page.
  python -I gif/make_videos.py [LABEL ...]      (default: every *-visual folder in <runs> with a new-round scene)
Opens each scene at ?t=0 (dawn) and records 90 s in real time. Output: report/img/video/<label>__<task>.mp4
(H.264, 960x540, about 2-4 MB each). Skips scenes whose automatic check says they draw nothing.
Run with the GPU otherwise idle: headless Chrome renders on the same card. Second 3D round, 2 Dec 2026: replaces
the 6-second GIFs (gif/make_gifs.py), since a GIF of a 90-second story would be tens of MB."""
import functools, http.server, json, shutil, subprocess, sys, tempfile, threading, os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RUNS = Path(os.environ.get("BENCH_RUNS", Path.home() / "bench-runs"))
OUT = ROOT / "report" / "img" / "video"
TASKS = {p.name for p in (ROOT / "tasks_visual").iterdir() if p.is_dir()}
SECS, FPS, W, H = 90, 10, 960, 540
# --master: full-quality recordings for YouTube (2 Dec 2026, after the user found the 960x540 / 10 fps page videos
# blurry and jerky). Chrome's screencast captures every painted frame with its timestamp; ffmpeg turns that into a
# steady 30 fps 1080p H.264 near-lossless file. Big (~100+ MB each), so kept in videos_youtube/, which is not exported.
MASTER = "--master" in sys.argv
if MASTER:
    sys.argv.remove("--master")
    OUT, W, H = ROOT / "videos_youtube", 1920, 1080


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        pass


def renders(task_dir: Path):
    r = ROOT / "results" / f"{task_dir.parent.name}.json"
    if not r.exists():
        return False
    for t in json.loads(r.read_text(encoding="utf-8")).get("tasks", []):
        if t.get("task") == task_dir.name:
            return bool((t.get("parts") or {}).get("renders"))
    return False


def one(label: str, task_dir: Path):
    work = task_dir / "work"
    if not (work / "scene.html").exists() or not renders(task_dir):
        return f"skip {label} {task_dir.name} (no working scene)"
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=str(work)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    frames = Path(tempfile.mkdtemp(prefix="vidframes-"))
    try:
        url = f"http://127.0.0.1:{srv.server_address[1]}/scene.html?t=0"
        p = subprocess.run(["node", str(ROOT / "gif" / "capture.mjs"), url, str(frames), str(SECS), str(FPS), str(W), str(H)]
                           + (["stream"] if MASTER else []), capture_output=True, text=True, timeout=SECS + 240)
        if p.returncode != 0:
            return f"FAIL {label} {task_dir.name}: {p.stderr.strip()[:200]}"
        fps = float(p.stdout.strip().splitlines()[-1])   # real capture rate, so the video plays at true speed
        if MASTER:   # videos_youtube/<setup>/<setup>__<task>.mp4 (one folder per setup, thumbnails/ beside them)
            key = label.removesuffix("-visual")
            mp4 = OUT / key / f"{key}__{task_dir.name}.mp4"
        else:
            mp4 = OUT / f"{label}__{task_dir.name}.mp4"
        mp4.parent.mkdir(parents=True, exist_ok=True)
        if MASTER:
            src = ["-f", "concat", "-safe", "0", "-i", str(frames / "frames.txt"), "-fps_mode", "cfr", "-r", "30"]
            enc = ["-crf", "16"]
        else:
            src = ["-framerate", f"{fps:.3f}", "-i", str(frames / "f%04d.jpg")]
            enc = ["-crf", "28"]
        q = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *src, "-c:v", "libx264", "-preset", "slow", *enc,
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", "-an", str(mp4)], capture_output=True, text=True)
        if q.returncode != 0:
            return f"FAIL {label} {task_dir.name}: ffmpeg {q.stderr.strip()[:200]}"
        return f"ok {mp4.name} {mp4.stat().st_size / 1e6:.1f} MB (captured at {fps:.1f} fps)"
    finally:
        srv.shutdown()
        shutil.rmtree(frames, ignore_errors=True)


def main():
    labels = sys.argv[1:] or sorted(d.name for d in RUNS.iterdir() if d.is_dir() and d.name.endswith("-visual"))
    for label in labels:
        for task_dir in sorted((RUNS / label).iterdir()):
            if task_dir.is_dir() and task_dir.name in TASKS:
                print(one(label, task_dir), flush=True)


if __name__ == "__main__":
    main()
