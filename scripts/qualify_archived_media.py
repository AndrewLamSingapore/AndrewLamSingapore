"""Read-only original/candidate media comparison; no owning repository writes."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import urllib.request
import zipfile
import threading
import http.server
from PIL import Image, ImageDraw
from playwright.sync_api import sync_playwright

ARCHIVE_SHA = "7300e1aeb576af1e662692f643e24e0559220d7f3cf6f754668369bc5470c587"
BASE = "https://raw.githubusercontent.com/AndrewLamSingapore/"
ALLOWED = {"authority-engine", "living-worlds", "sky-tablet"}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def run(*args):
    return subprocess.check_output(args, stderr=subprocess.STDOUT)


def probe(path):
    j = json.loads(run("ffprobe", "-v", "error", "-count_frames", "-show_streams", "-show_format", "-of", "json", str(path)))
    v = next(s for s in j["streams"] if s["codec_type"] == "video")
    return {"duration": float(j["format"]["duration"]), "width": v["width"], "height": v["height"],
            "frames": int(v["nb_read_frames"]), "codec": v["codec_name"], "pixel_format": v["pix_fmt"],
            "audio": [s["codec_name"] for s in j["streams"] if s["codec_type"] == "audio"]}


def audio_hash(path):
    return run("ffmpeg", "-v", "error", "-xerror", "-i", str(path), "-map", "0:a:0",
               "-c:a", "pcm_s16le", "-f", "hash", "-hash", "sha256", "-").decode().strip()


def compare(archive, out):
    assert sha(archive.read_bytes()) == ARCHIVE_SHA, "unexpected artifact bytes"
    out.mkdir(parents=True, exist_ok=True)
    assets = out / "assets"
    assets.mkdir(exist_ok=True)
    rows = []
    with zipfile.ZipFile(archive) as z:
        report = json.loads(z.read("report.json"))
        cases = [c for c in report["candidates"] if c["kind"] == "video"]
        assert len(cases) == 8
        for i, c in enumerate(cases):
            assert c["repository"] in ALLOWED and len(c["revision"]) == 40
            assert all(ch in "0123456789abcdef" for ch in c["revision"])
            rel = Path(c["source"])
            assert not rel.is_absolute() and ".." not in rel.parts and rel.suffix == ".mp4"
            candidate = z.read(c["artifact"])
            assert len(candidate) == c["candidate_bytes"] and sha(candidate) == c["candidate_sha256"]
            request = urllib.request.Request(BASE + c["repository"] + "/" + c["revision"] + "/" + c["source"],
                                             headers={"User-Agent": "bounded-media-qualification"})
            with urllib.request.urlopen(request, timeout=45) as response:
                original = response.read(c["original_bytes"] + 1)
            assert len(original) == c["original_bytes"] and sha(original) == c["original_sha256"]
            a, b = assets / f"{i}-original.mp4", assets / f"{i}-candidate.mp4"
            a.write_bytes(original)
            b.write_bytes(candidate)
            pa, pb = probe(a), probe(b)
            structural = all(pa[k] == pb[k] for k in ("width", "height", "frames", "audio")) and abs(pa["duration"]-pb["duration"]) < .05
            run("ffmpeg", "-v", "error", "-xerror", "-threads", "2", "-i", str(b), "-f", "null", "-")
            stats = out / f"{i}-ssim.txt"
            run("ffmpeg", "-v", "error", "-threads", "2", "-i", str(a), "-threads", "2", "-i", str(b),
                "-filter_complex", f"[0:v]setpts=PTS-STARTPTS[x];[1:v]setpts=PTS-STARTPTS[y];[x][y]ssim=stats_file={stats}",
                "-an", "-f", "null", "-")
            values = [float(line.split("All:")[1].split()[0]) for line in stats.read_text().splitlines()]
            assert len(values) == pa["frames"] == pb["frames"], "incomplete frame comparison"
            sheet = Image.new("RGB", (1280, 4 * 385), "white")
            draw = ImageDraw.Draw(sheet)
            for j, f in enumerate((.1, .35, .6, .85)):
                for k, p in enumerate((a,b)):
                    still = assets / f"{i}-{j}-{k}.png"
                    run("ffmpeg", "-v", "error", "-y", "-ss", str(pa["duration"] * f), "-i", str(p),
                        "-frames:v", "1", "-vf", "scale=640:-2", str(still))
                    im = Image.open(still).convert("RGB")
                    sheet.paste(im, (k*640, j*385+24))
                    draw.text((k*640+5, j*385+4), f"{'original' if k == 0 else 'candidate'} {f:.0%}", fill="black")
                    still.unlink()
            sheet.save(out / f"{i}-comparison.jpg", quality=94)
            rows.append({"repository": c["repository"], "source": c["source"], "revision": c["revision"],
                         "original_sha256": c["original_sha256"], "candidate_sha256": c["candidate_sha256"],
                         "savings_bytes": c["savings"], "structural_match": structural,
                         "ssim_mean": sum(values)/len(values), "ssim_min": min(values), "frames_compared": len(values),
                         "decoded_audio_identical": audio_hash(a) == audio_hash(b), "candidate": b.name})
    return rows


def browser_checks(out, rows):
    class RangeMedia(http.server.BaseHTTPRequestHandler):
        """Serve only the sixteen known MP4 files with single byte-range support."""
        def log_message(self, *args):
            pass

        def do_GET(self):
            self.serve_media(True)

        def do_HEAD(self):
            self.serve_media(False)

        def serve_media(self, body):
            import re
            if self.path == "/":
                self.send_response(200)
                self.send_header("Content-Type", "text/html")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if not re.fullmatch(r"/[0-7]-(original|candidate)[.]mp4", self.path):
                self.send_error(404)
                return
            file = out / "assets" / self.path[1:]
            size = file.stat().st_size
            start, end = 0, size - 1
            header = self.headers.get("Range")
            if header:
                match = re.fullmatch(r"bytes=([0-9]*)-([0-9]*)", header)
                if match and (match[1] or match[2]):
                    if not match[1]:
                        start = max(0, size - int(match[2]))
                    else:
                        start = int(match[1])
                        end = min(end, int(match[2])) if match[2] else end
                if not match or not (match[1] or match[2]) or start > end:
                    self.send_response(416)
                    self.send_header("Content-Range", f"bytes */{size}")
                    self.send_header("Content-Length", "0")
                    self.end_headers()
                    return
            self.send_response(206 if header else 200)
            self.send_header("Accept-Ranges", "bytes")
            self.send_header("Content-Type", "video/mp4")
            self.send_header("Content-Length", str(end-start+1))
            if header:
                self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
            self.end_headers()
            if body:
                try:
                    with file.open("rb") as stream:
                        stream.seek(start)
                        remaining = end-start+1
                        while remaining:
                            chunk = stream.read(min(65536, remaining))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            remaining -= len(chunk)
                except (BrokenPipeError, ConnectionResetError):
                    pass

    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), RangeMedia)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page()
            page.goto(f"http://127.0.0.1:{server.server_port}/")
            base = f"http://127.0.0.1:{server.server_port}"
            for row in rows:
                req = urllib.request.Request(base + "/" + row["candidate"], headers={"Range": "bytes=0-15"})
                with urllib.request.urlopen(req, timeout=5) as response:
                    assert response.status == 206 and len(response.read()) == 16
                    assert response.headers["Content-Range"].startswith("bytes 0-15/")
            for row in rows:
                url = f"http://127.0.0.1:{server.server_port}/{row['candidate']}"
                for variant in ("original", "candidate"):
                    target = url.replace("-candidate.mp4", f"-{variant}.mp4")
                    row["browser" if variant == "candidate" else "original_browser"] = page.evaluate("""async ({url, full}) => {
                    const v=document.createElement('video'); v.muted=true; v.playsInline=true; document.body.append(v);
                    const wait=(event,ms)=>new Promise((resolve,reject)=>{
                        const timer=setTimeout(()=>reject(Error(event+' timeout')),ms);
                        v.addEventListener(event,()=>{clearTimeout(timer);resolve()},{once:true});
                        v.addEventListener('error',()=>{clearTimeout(timer);reject(Error('media error'))},{once:true});
                    });
                    try {
                        let loaded=wait('loadeddata',15000); v.src=url; await loaded;
                        let seek=wait('seeked',10000); v.currentTime=v.duration*.8; await seek;
                        const requested=v.duration*.8, actual=v.currentTime;
                        const seekOK=Math.abs(actual-requested)<.2 && !v.seeking;
                        if (!full) return {seek_ok:seekOK,requested,actual,pass:seekOK};
                        seek=wait('seeked',10000); v.currentTime=0; await seek;
                        const ended=wait('ended',(v.duration+35)*1000); await v.play(); await ended;
                        let covered=0; for(let i=0;i<v.played.length;i++)covered+=v.played.end(i)-v.played.start(i);
                        return {seek_ok:seekOK,requested,actual,ended:v.ended,played_seconds:covered,duration:v.duration,
                                pass:seekOK&&v.ended&&covered>=v.duration-.5};
                    }catch(e){return {pass:false,error:String(e)}}
                    finally{v.pause();v.removeAttribute('src');v.load();v.remove()}
                }""", {"url": target, "full": variant == "candidate"})
            browser.close()
    finally:
        server.shutdown()


if __name__ == "__main__":
    archive, out = map(Path, sys.argv[1:])
    rows = compare(archive, out)
    browser_checks(out, rows)
    report = {"scope": "original archived 8-video candidate set; not conservative later encodes",
              "visual_audio_acceptance": "manual comparison still required",
              "physical_device_or_cdn_verified": False, "production_modified": False, "results": rows}
    (out / "comparison-report.json").write_text(json.dumps(report, indent=2, allow_nan=False))
    print(json.dumps(report, indent=2))
    assert all(r["structural_match"] and r["original_browser"]["pass"] and r["browser"]["pass"] for r in rows)
