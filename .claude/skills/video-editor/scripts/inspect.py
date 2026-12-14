#!/usr/bin/env python3
"""Look at a video: timestamped contact sheets + cut list + pacing numbers.

usage: inspect.py <video> <out_dir> [--fps 1] [--at 12.5 40 61] [--cols 5] [--rows 4]

Use it two ways:
  1. QA a render  -> open the sheets and check captions, b-roll, cards, end card.
  2. Learn a style -> run on a reference video, read the sheets, fill a styles/*.json.
--at writes full-resolution single frames instead of sheets (to read small text).
"""
import argparse, glob, json, os, re, subprocess


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("video"); ap.add_argument("out_dir")
    ap.add_argument("--fps", type=float, default=1.0)
    ap.add_argument("--at", type=float, nargs="*")
    ap.add_argument("--cols", type=int, default=5); ap.add_argument("--rows", type=int, default=4)
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)

    if a.at:
        for t in a.at:
            out = os.path.join(a.out_dir, f"frame_{t:07.2f}.jpg")
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(t), "-i", a.video,
                            "-frames:v", "1", "-q:v", "3", out], check=True)
            print(out)
        return

    for f in glob.glob(os.path.join(a.out_dir, "sheet_*.jpg")):
        os.remove(f)
    vf = (f"fps={a.fps},scale=288:-2,drawtext=text='%{{pts\\:hms}}':x=6:y=6:fontsize=22:"
          f"fontcolor=yellow:box=1:boxcolor=black@0.7,tile={a.cols}x{a.rows}")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.video, "-vf", vf, "-q:v", "4",
                    os.path.join(a.out_dir, "sheet_%02d.jpg")], check=True)

    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                        "format=duration:stream=codec_type,width,height,r_frame_rate",
                        "-of", "json", a.video], capture_output=True, text=True)
    info = json.loads(r.stdout)
    dur = float(info["format"]["duration"])
    v = next(s for s in info["streams"] if s["codec_type"] == "video")
    r = subprocess.run(["ffmpeg", "-i", a.video, "-vf", "select='gt(scene,0.3)',showinfo",
                        "-an", "-f", "null", "-"], capture_output=True, text=True)
    cuts = [round(float(x), 2) for x in re.findall(r"pts_time:([0-9.]+)", r.stderr)]
    rep = {"duration": round(dur, 2), "size": f"{v['width']}x{v['height']}", "fps": v["r_frame_rate"],
           "hard_cuts": cuts, "avg_shot_s": round(dur / (len(cuts) + 1), 2),
           "sheets": sorted(glob.glob(os.path.join(a.out_dir, "sheet_*.jpg")))}
    with open(os.path.join(a.out_dir, "report.json"), "w") as f:
        json.dump(rep, f, indent=1)
    print(json.dumps(rep, indent=1))


if __name__ == "__main__":
    main()
