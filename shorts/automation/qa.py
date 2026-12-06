#!/usr/bin/env python3
"""Frame check agent: automatic checks on a finished Short, plus a contact sheet
and cover frame for a visual review.

Usage: python3 qa.py <video.mp4> <out_dir> [cover_seconds]
Writes: out_dir/qa.json, out_dir/contact-sheet.jpg, out_dir/cover.jpg
Exits with code 1 when a check fails.
"""
import json, os, re, subprocess, sys

def probe(path):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
        "stream=codec_type,width,height,r_frame_rate:format=duration", "-of", "json", path],
        capture_output=True, text=True).stdout
    return json.loads(out)

def main():
    video, out = sys.argv[1], sys.argv[2]
    cover_at = float(sys.argv[3]) if len(sys.argv) > 3 else 1.5
    os.makedirs(out, exist_ok=True)
    p = probe(video)
    v = next(s for s in p["streams"] if s["codec_type"] == "video")
    has_audio = any(s["codec_type"] == "audio" for s in p["streams"])
    dur = float(p["format"]["duration"])

    vol = subprocess.run(["ffmpeg", "-i", video, "-af", "volumedetect", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    mean = float((re.search(r"mean_volume: ([-\d.]+)", vol) or [0, -99])[1])
    peak = float((re.search(r"max_volume: ([-\d.]+)", vol) or [0, -99])[1])

    black = subprocess.run(["ffmpeg", "-i", video, "-vf", "blackdetect=d=0.5:pix_th=0.05",
                            "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    black_spans = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", black)

    frozen = subprocess.run(["ffmpeg", "-i", video, "-vf", "freezedetect=n=0.001:d=3",
                             "-an", "-f", "null", "-"], capture_output=True, text=True).stderr
    frozen_spans = re.findall(r"freeze_start: ([\d.]+)", frozen)

    checks = {
        "size 1080x1920": (v["width"], v["height"]) == (1080, 1920),
        "length 20 to 59 s": 20 <= dur <= 59,
        "has audio": has_audio,
        "loudness ok (mean -30 to -12 dB)": -30 <= mean <= -12,
        "no clipping (peak below -0.3 dB)": peak < -0.3,
        "no black gaps": not black_spans,
        "no frozen picture over 3 s": not frozen_spans,
    }

    # Contact sheet: 16 frames spread across the video, 4 x 4 grid.
    step = dur / 16
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", video, "-vf",
        f"fps=1/{step:.3f},scale=270:480,tile=4x4", "-frames:v", "1",
        os.path.join(out, "contact-sheet.jpg")], check=True)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(cover_at), "-i", video,
        "-frames:v", "1", "-q:v", "2", os.path.join(out, "cover.jpg")], check=True)

    report = {"video": video, "seconds": round(dur, 2), "mean_db": mean, "peak_db": peak,
              "black": black_spans, "frozen": frozen_spans, "checks": checks,
              "passed": all(checks.values())}
    json.dump(report, open(os.path.join(out, "qa.json"), "w"), indent=1)
    for name, ok in checks.items():
        print(("PASS  " if ok else "FAIL  ") + name)
    print("Contact sheet:", os.path.join(out, "contact-sheet.jpg"))
    sys.exit(0 if report["passed"] else 1)

if __name__ == "__main__":
    main()
