#!/usr/bin/env python3
"""Render edit.json -> MP4. One ffmpeg pass, deterministic.

usage: render.py <edit.json> <out.mp4> [--draft] [--no-captions] [--print-cmd]

--draft  half resolution, fast preset (for checking cuts and timing)
Also writes <out>.timeline.json: every kept word and caption in OUTPUT time.
Schema of edit.json: references/edit-file.md
"""
import argparse, json, os, shutil, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
FONTS = os.path.join(SKILL, "assets", "fonts")
IMG_EXT = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def die(msg):
    sys.exit(f"render.py: {msg}")


def even(x):
    return max(2, int(round(x / 2.0)) * 2)


def deep_merge(a, b):
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = deep_merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def load_style(name, base_dir):
    for p in (os.path.join(base_dir, name), name, os.path.join(SKILL, "styles", name + ".json")):
        if os.path.isfile(p):
            with open(p) as f:
                return json.load(f)
    die(f"style '{name}' not found (looked in project dir and {SKILL}/styles)")


def probe(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                        "stream=width,height,color_transfer:stream_side_data=rotation:format=duration",
                        "-of", "json", path], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}")
    st = (j.get("streams") or [{}])[0]
    w, h = st.get("width", 0), st.get("height", 0)
    for sd in st.get("side_data_list", []) or []:
        if abs(int(sd.get("rotation", 0))) in (90, 270):
            w, h = h, w
    dur = float(j.get("format", {}).get("duration", 0) or 0)
    return {"w": w, "h": h, "dur": dur, "trc": st.get("color_transfer", "")}


def has_audio(path):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries",
                        "stream=index", "-of", "csv=p=0", path], capture_output=True, text=True)
    return bool(r.stdout.strip())


def hexrgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def ass_color(c):
    r, g, b = hexrgb(c)
    return f"&H00{b:02X}{g:02X}{r:02X}"


def ass_time(t):
    t = max(0.0, t)
    h = int(t // 3600); m = int(t % 3600 // 60); s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


# ---------- Pillow graphics ----------

def font(file, size):
    from PIL import ImageFont
    return ImageFont.truetype(os.path.join(FONTS, file), max(6, int(size)))


def boxed_lines(text, st, k, W, path):
    """Each line in its own rounded box, centred. Returns (path, x, y_offset_from_top, w, h)."""
    from PIL import Image, ImageDraw
    f = font(st["font_file"], st["size"] * k)
    px, py, rad = st["pad_x"] * k, st["pad_y"] * k, st["radius"] * k
    lines = [l for l in text.split("\n") if l.strip()]
    probe_d = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    asc, desc = f.getmetrics()
    lh = asc + desc
    widths = [probe_d.textlength(l, font=f) for l in lines]
    bw = [int(w + 2 * px) for w in widths]
    bh = int(lh + 2 * py)
    step = bh - int(6 * k)  # boxes overlap slightly so they read as one shape
    iw = min(W, max(bw)); ih = step * (len(lines) - 1) + bh
    img = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    for i, l in enumerate(lines):
        x0 = (iw - bw[i]) // 2; y0 = i * step
        d.rounded_rectangle([x0, y0, x0 + bw[i], y0 + bh], radius=int(rad), fill=hexrgb(st["box_color"]) + (255,))
    for i, l in enumerate(lines):
        x0 = (iw - bw[i]) // 2; y0 = i * step
        d.text((x0 + px, y0 + py), l, font=f, fill=hexrgb(st["text_color"]) + (255,))
    img.save(path)
    return path, (W - iw) // 2, iw, ih


def plain_text(text, file, size, path, opacity=1.0, stroke=0):
    from PIL import Image, ImageDraw
    f = font(file, size)
    lines = text.split("\n")
    d0 = ImageDraw.Draw(Image.new("RGBA", (4, 4)))
    asc, desc = f.getmetrics(); lh = int((asc + desc) * 1.15)
    ws = [d0.textlength(l, font=f) for l in lines]
    iw = int(max(ws)) + 2 * stroke + 4; ih = lh * len(lines) + 2 * stroke + 4
    img = Image.new("RGBA", (iw, ih), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    a = int(255 * opacity)
    for i, l in enumerate(lines):
        d.text(((iw - ws[i]) / 2, stroke + 2 + i * lh), l, font=f, fill=(255, 255, 255, a),
               stroke_width=stroke, stroke_fill=(0, 0, 0, a))
    img.save(path)
    return path, iw, ih


def round_mask(w, h, radius, path):
    from PIL import Image, ImageDraw
    img = Image.new("L", (w, h), 0)
    ImageDraw.Draw(img).rounded_rectangle([0, 0, w - 1, h - 1], radius=int(radius), fill=255)
    img.save(path)
    return path


# ---------- main ----------

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("edit"); ap.add_argument("out")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--no-captions", action="store_true")
    ap.add_argument("--print-cmd", action="store_true")
    a = ap.parse_args()

    edit_path = os.path.abspath(a.edit)
    base = os.path.dirname(edit_path)
    with open(edit_path) as f:
        E = json.load(f)
    P = lambda p: p if os.path.isabs(p) else os.path.normpath(os.path.join(base, p))

    style = deep_merge(load_style(E.get("style", "talking-head-explainer"), base), E.get("style_overrides"))
    W, H, FPS = style["output"]["width"], style["output"]["height"], style["output"]["fps"]
    if a.draft:
        W, H = even(W / 2), even(H / 2)
    k = W / 1080.0

    src = P(E["source"])
    if not os.path.isfile(src):
        die(f"source not found: {src}")
    sp = probe(src)
    if not has_audio(src):
        die("source has no audio track")
    with open(P(E["words"])) as f:
        words = json.load(f)

    # ---- timeline: source time -> output time
    segs = E["segments"]
    if not segs:
        die("no segments")
    t = 0.0; prev_end = -1.0
    for i, s in enumerate(segs):
        if s["end"] <= s["start"]:
            die(f"segment {i} has end <= start")
        if s["start"] < prev_end - 1e-6:
            die(f"segment {i} overlaps the one before it (segments must be in source order)")
        if s["end"] > sp["dur"] + 0.05:
            die(f"segment {i} ends at {s['end']}s but the source is {sp['dur']:.2f}s")
        prev_end = s["end"]
        s["_out"] = t
        t += s["end"] - s["start"]
    speech_total = t

    ec = E.get("end_card") or None
    ecs = deep_merge(style.get("end_card", {}), ec or {})
    hold = float(ecs.get("seconds", 0)) if ec and ecs.get("hold", True) else 0.0
    total = speech_total + hold

    mapped = []
    for w in words:
        mid = (w["start"] + w["end"]) / 2
        for s in segs:
            if s["start"] <= mid < s["end"]:
                os_ = s["_out"] + max(0.0, w["start"] - s["start"])
                oe = s["_out"] + min(w["end"], s["end"]) - s["start"]
                mapped.append({"id": w["id"], "text": w["text"], "start": round(os_, 3), "end": round(max(oe, os_ + 0.05), 3)})
                break
    wout = {m["id"]: m for m in mapped}

    def window(item, what):
        def one(key_t, key_w, idx):
            if key_t in item:
                return float(item[key_t])
            wid = item.get(key_w)
            if wid is None:
                die(f"{what}: needs '{key_t}' (output seconds) or '{key_w}' (word id)")
            if wid not in wout:
                die(f"{what}: word {wid} is not in the cut (it was removed or never existed)")
            return wout[wid]["start" if idx == 0 else "end"]
        s, e = one("start", "from_word", 0), one("end", "to_word", 1)
        e = min(e, total)
        if e - s < 0.2:
            die(f"{what}: window {s:.2f}-{e:.2f}s is too short")
        return round(s, 3), round(e, 3)

    work = tempfile.mkdtemp(prefix="vedit_")
    shutil.copytree(FONTS, os.path.join(work, "fonts"))

    inputs = [["-i", src]]

    def add_input(args):
        inputs.append(args)
        return len(inputs) - 1

    def still(path, dur=None):
        return add_input(["-loop", "1", "-framerate", str(FPS), "-t", f"{dur or total:.3f}", "-i", path])

    fg = []  # filter graph lines

    # ---- base: cut + punch-in
    zmax = max(float(s.get("zoom", 1.0)) for s in segs)
    PW, PH = even(W * zmax), even(H * zmax)
    ay = style["cut"].get("zoom_anchor_y", 0.5)
    hdr = ""
    if sp["trc"] in ("arib-std-b67", "smpte2084"):
        hdr = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
               "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
    n = len(segs)
    fg.append(f"[0:v]{hdr}fps={FPS},scale={PW}:{PH}:force_original_aspect_ratio=increase,crop={PW}:{PH},setsar=1,"
              f"format=yuv420p,split={n}" + "".join(f"[s{i}]" for i in range(n)))
    fg.append(f"[0:a]aresample=48000,asplit={n}" + "".join(f"[r{i}]" for i in range(n)))
    for i, s in enumerate(segs):
        z = float(s.get("zoom", 1.0)); d = s["end"] - s["start"]
        cw, ch = even(W * zmax / z), even(H * zmax / z)
        cw = min(cw, PW); ch = min(ch, PH)
        x, y = (PW - cw) // 2, int((PH - ch) * ay)
        fg.append(f"[s{i}]trim=start={s['start']}:end={s['end']},setpts=PTS-STARTPTS,"
                  f"crop={cw}:{ch}:{x}:{y},scale={W}:{H},setsar=1[v{i}]")
        fd = min(0.012, d / 4)
        fg.append(f"[r{i}]atrim=start={s['start']}:end={s['end']},asetpts=PTS-STARTPTS,"
                  f"afade=t=in:d={fd},afade=t=out:st={d - fd:.4f}:d={fd}[a{i}]")
    fg.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[cat][acat]")
    cur = "cat"
    if hold:
        fg.append(f"[cat]tpad=stop_mode=clone:stop_duration={hold}[held]"); cur = "held"

    step = [0]

    def nxt():
        step[0] += 1
        return f"x{step[0]}"

    # ---- b-roll
    bs = style["broll"]
    brolls = []
    for i, b in enumerate(E.get("broll") or []):
        p = P(b["src"])
        if not os.path.isfile(p):
            die(f"broll[{i}]: file not found: {p}")
        s, e = window(b, f"broll[{i}]")
        brolls.append(dict(b, _p=p, _s=s, _e=e, _layout=b.get("layout", bs.get("default_layout", "pip"))))
    pips = [b for b in brolls if b["_layout"] == "pip"]
    pip_labels = []
    if pips:
        ps = bs["pip"]
        fx, fy, fw, fh = ps["face_crop"]
        pw = even(W * ps["width"]); ph = even(pw * (fh * H) / (fw * W))
        m = round_mask(pw, ph, ps["radius"] * k, os.path.join(work, "pipmask.png"))
        mi = still(m)
        a_, b_ = nxt(), nxt()
        fg.append(f"[{cur}]split=2[{a_}][{b_}]")
        cur = a_
        pip_labels = [f"pip{j}" for j in range(len(pips))]
        fg.append(f"[{b_}]crop={even(fw * W)}:{even(fh * H)}:{int(fx * W)}:{int(fy * H)},scale={pw}:{ph},format=rgba[pipc];"
                  f"[{mi}:v]format=gray[pipm];[pipc][pipm]alphamerge,split={len(pips)}" + "".join(f"[{l}]" for l in pip_labels))
        pip_xy = (W - pw - int(ps["margin"] * k), H - ph - int(ps["margin"] * k))

    for i, b in enumerate(brolls):
        s, e, d = b["_s"], b["_e"], b["_e"] - b["_s"]
        en = f"enable='between(t,{s},{e})'"
        is_img = os.path.splitext(b["_p"])[1].lower() in IMG_EXT
        bp = probe(b["_p"])
        if not bp["w"]:
            die(f"broll[{i}]: cannot read {b['_p']}")
        if is_img:
            bi = still(b["_p"], d + 0.1)
        else:
            bi = add_input(["-stream_loop", "-1", "-ss", str(b.get("src_start", 0)), "-t", f"{d + 0.1:.3f}", "-i", b["_p"]])
        layout = b["_layout"]
        fit = b.get("fit") or ("cover" if layout == "full" or (layout == "pip" and bp["h"] > bp["w"]) else "contain")
        lab = f"b{i}"
        if layout in ("full", "pip") and fit == "cover":
            drift = bs.get("image_zoom", 0) if is_img else 0
            cw_, ch_ = even(W * (1 + drift)), even(H * (1 + drift))
            fg.append(f"[{bi}:v]fps={FPS},scale={cw_}:{ch_}:force_original_aspect_ratio=increase,"
                      f"crop={W}:{H}:x='(in_w-{W})*min(t/{d:.3f},1)':y='(in_h-{H})/2',setsar=1,"
                      f"setpts=PTS-STARTPTS+{s}/TB[{lab}]")
            ox, oy = 0, 0
        else:
            ax, ay_, aw, ah = bs["card_area"] if layout == "card" else bs["pip_area"]
            if layout == "full":
                ax, ay_, aw, ah = 0, 0, 1, 1
            box_w, box_h = aw * W, ah * H
            sc = min(box_w / bp["w"], box_h / bp["h"])
            sw, sh = even(bp["w"] * sc), even(bp["h"] * sc)
            m = round_mask(sw, sh, bs.get("radius", 0) * k, os.path.join(work, f"bmask{i}.png"))
            mi = still(m, d + 0.1)
            fg.append(f"[{bi}:v]fps={FPS},scale={sw}:{sh},setsar=1,format=rgba[{lab}c];[{mi}:v]format=gray[{lab}m];"
                      f"[{lab}c][{lab}m]alphamerge,setpts=PTS-STARTPTS+{s}/TB[{lab}]")
            ox = int(ax * W + (box_w - sw) / 2)
            oy = int(ay_ * H) if layout != "full" else int((H - sh) / 2)
            if layout in ("pip", "full"):
                o = nxt()
                fg.append(f"[{cur}]drawbox=x=0:y=0:w=iw:h=ih:color=black:t=fill:{en}[{o}]"); cur = o
        o = nxt()
        fg.append(f"[{cur}][{lab}]overlay={ox}:{oy}:{en}:eof_action=pass[{o}]"); cur = o
        if layout == "pip":
            o = nxt()
            fg.append(f"[{cur}][{pip_labels.pop(0)}]overlay={pip_xy[0]}:{pip_xy[1]}:{en}:eof_action=pass[{o}]"); cur = o

    # ---- captions
    caps = []
    cs = style["captions"]
    cap_cfg = E.get("captions") or {}
    if cap_cfg.get("enabled", True) and not a.no_captions:
        ov = cap_cfg.get("overrides", {})
        hide = set(cap_cfg.get("hide", []))
        chunk = []

        def flush():
            if chunk:
                caps.append({"start": chunk[0]["start"], "end": chunk[-1]["end"],
                             "text": " ".join(c["text"] for c in chunk), "ids": [c["id"] for c in chunk]})
                chunk.clear()
        for m_ in mapped:
            if m_["id"] in hide:
                flush(); continue
            txt = ov.get(m_["id"], m_["text"])
            if not txt:
                continue
            cur_txt = " ".join(c["text"] for c in chunk)
            if chunk and (len(chunk) >= cs["max_words"] or len(cur_txt) + 1 + len(txt) > cs["max_chars"]
                          or chunk[-1]["text"][-1:] in ".?!,;:" or m_["start"] - chunk[-1]["end"] > 0.6):
                flush()
            chunk.append({"id": m_["id"], "text": txt, "start": m_["start"], "end": m_["end"]})
        flush()
        for i, c in enumerate(caps):
            nxt_start = caps[i + 1]["start"] if i + 1 < len(caps) else speech_total
            c["end"] = round(min(nxt_start, c["end"] + 0.5), 3)
        pip_y = bs["pip"].get("caption_y", cs["y"])
        lines = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}",
                 "ScaledBorderAndShadow: yes", "WrapStyle: 2", "", "[V4+ Styles]",
                 "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, "
                 "Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
                 f"Style: C,{cs['font']},{int(cs['size'] * k)},{ass_color(cs['color'])},&H00FFFFFF,{ass_color(cs['outline_color'])},"
                 f"&H96000000,-1,0,0,0,100,100,0,0,1,{cs['outline'] * k:.1f},{cs['shadow'] * k:.1f},5,20,20,20,1",
                 "", "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
        for c in caps:
            in_pip = any(b["_layout"] == "pip" and b["_s"] <= c["start"] < b["_e"] for b in brolls)
            y = int((pip_y if in_pip else cs["y"]) * H)
            txt = c["text"].replace("{", "(").replace("}", ")").replace("\n", " ")
            if cs.get("case") == "upper":
                txt = txt.upper()
            lines.append(f"Dialogue: 0,{ass_time(c['start'])},{ass_time(c['end'])},C,,0,0,0,,{{\\pos({W // 2},{y})}}{txt}")
        with open(os.path.join(work, "captions.ass"), "w") as f:
            f.write("\n".join(lines) + "\n")
        o = nxt()
        fg.append(f"[{cur}]ass=captions.ass:fontsdir=fonts[{o}]"); cur = o

    # ---- graphics: hook, cards, watermark
    def overlay_png(path, x, y, s=None, e=None):
        nonlocal cur
        i = still(path)
        o = nxt()
        en = f":enable='between(t,{s},{e})'" if s is not None else ""
        fg.append(f"[{cur}][{i}:v]overlay={int(x)}:{int(y)}{en}:eof_action=pass[{o}]"); cur = o

    hook = E.get("hook") or {}
    if hook.get("text"):
        hs = style["hook"]
        p, x, _, _ = boxed_lines(hook["text"], hs, k, W, os.path.join(work, "hook.png"))
        overlay_png(p, x, hs["y"] * H, hook.get("start", 0), min(hook.get("end", hs.get("seconds", 8)), total))
    for i, c in enumerate(E.get("cards") or []):
        s, e = window(c, f"cards[{i}]")
        st_ = deep_merge(style["card"], c.get("style"))
        p, x, _, _ = boxed_lines(c["text"], st_, k, W, os.path.join(work, f"card{i}.png"))
        overlay_png(p, x, st_["y"] * H, s, e)
    wm = deep_merge(style.get("watermark", {}), {"text": E["watermark"]} if E.get("watermark") else {})
    if wm.get("text"):
        p, iw, ih = plain_text(wm["text"], "Inter-SemiBold.otf", wm["size"] * k, os.path.join(work, "wm.png"),
                               opacity=wm.get("opacity", 0.9), stroke=max(1, int(2 * k)))
        overlay_png(p, wm["x"] * W - iw / 2, wm["y"] * H, 0, speech_total)

    # ---- end card
    if ec:
        secs = float(ecs.get("seconds", 3.5))
        s0 = total - secs
        o = nxt()
        fg.append(f"[{cur}]drawbox=x=0:y=0:w=iw:h=ih:color=black@{ecs.get('dim', 0.7)}:t=fill:"
                  f"enable='gte(t,{s0:.3f})'[{o}]"); cur = o
        text = "\n".join(x for x in (ecs.get("line"), ecs.get("handle")) if x)
        if text:
            p, iw, ih = plain_text(text, "Inter-Bold.otf", ecs.get("size", 44) * k, os.path.join(work, "end.png"))
            overlay_png(p, (W - iw) / 2, (H - ih) / 2, round(s0, 3), total)

    fg.append(f"[{cur}]format=yuv420p[vout]")

    # ---- audio
    au = style.get("audio", {})
    chain = f"[acat]highpass=f=70,loudnorm=I={au.get('lufs', -14)}:TP=-1.5:LRA=11,aresample=48000"
    if hold:
        chain += f",apad=pad_dur={hold}"
    music = E.get("music")
    if music and music.get("src"):
        mp = P(music["src"])
        if not os.path.isfile(mp):
            die(f"music not found: {mp}")
        mi = add_input(["-stream_loop", "-1", "-t", f"{total:.3f}", "-i", mp])
        g = music.get("gain_db", au.get("music_gain_db", -24))
        fg.append(chain + ",asplit=2[vo1][vo2]")
        fg.append(f"[{mi}:a]aresample=48000,volume={g}dB,afade=t=out:st={max(0, total - 1.2):.3f}:d=1.2[mus];"
                  f"[mus][vo2]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=500[duck];"
                  f"[vo1][duck]amix=inputs=2:normalize=0:duration=first[aout]")
    else:
        fg.append(chain + "[aout]")

    out = os.path.abspath(a.out)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    cmd = ["ffmpeg", "-v", "error", "-y"]
    for i_ in inputs:
        cmd += i_
    cmd += ["-filter_complex", ";".join(fg), "-map", "[vout]", "-map", "[aout]", "-t", f"{total:.3f}",
            "-c:v", "libx264", "-preset", "veryfast" if a.draft else "medium", "-crf", "26" if a.draft else "18",
            "-r", str(FPS), "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out]
    if a.print_cmd:
        print(" ".join(cmd))
    r = subprocess.run(cmd, cwd=work)
    if r.returncode != 0:
        die(f"ffmpeg failed (work dir kept: {work})")
    shutil.rmtree(work, ignore_errors=True)

    cuts = [round(s["_out"], 3) for s in segs[1:]]
    tl = {"duration": round(total, 3), "speech_duration": round(speech_total, 3), "cuts": cuts,
          "words": mapped, "captions": caps,
          "broll": [{"src": b["src"], "layout": b["_layout"], "start": b["_s"], "end": b["_e"]} for b in brolls]}
    with open(os.path.splitext(out)[0] + ".timeline.json", "w") as f:
        json.dump(tl, f, indent=1)
    wps = len(mapped) / speech_total if speech_total else 0
    print(f"{out}: {total:.1f}s, {W}x{H}, {len(segs)} segments, {len(brolls)} b-roll, "
          f"{len(caps)} captions, {wps:.1f} words/s")


if __name__ == "__main__":
    main()
