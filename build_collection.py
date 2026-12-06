#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 bb-video/videos 下的宋词成片整理成统一合集目录，并生成清单。
以后有新作品：在 SOURCES 里加一行，或把项目目录放进源目录后重跑本脚本即可。
"""
import os, re, shutil, json

SRC = r"C:/Users/Administrator/.workbuddy/skills/bb-video/videos"
DST = r"D:/Users/Administrator/WorkBuddy/2026-12-06-12-25-50/宋词三百首"

# 目录名规则: 序号-slug序号作者词牌  ->  解析 序号/作者/词牌
PAT = re.compile(r"^(\d{3})-[a-z]+\d{3}(.+)$")

def parse_entry(name):
    m = PAT.match(name)
    if not m:
        return None
    no = m.group(1)
    rest = m.group(2)  # 例: 晏殊踏莎行
    # 作者取常见二字/三字姓氏，词牌为剩余部分
    authors = ["钱惟演","范仲淹","晏殊","张先","宋祁","韩缜","赵佶","苏轼","欧阳修","柳永","周邦彦","李清照","辛弃疾","姜夔","吴文英"]
    author = next((a for a in authors if rest.startswith(a)), None)
    cipai = rest[len(author):] if author else rest
    return {"no": no, "author": author or "", "cipai": cipai, "dir": name}

def pick_video(d):
    # 优先 16:9 成片；否则退回 video.mp4；再退回任意 mp4
    out = os.path.join(d, "out")
    # 优先 1080p 原画质；很多项目的 video-16x9.mp4 其实是 960x540 低清版
    for fn in ["video-16x9-1080p.mp4", "video-16x9.mp4", "video.mp4"]:
        p = os.path.join(out, fn)
        if os.path.isfile(p):
            return p
    for fn in os.listdir(out) if os.path.isdir(out) else []:
        if fn.lower().endswith(".mp4"):
            return os.path.join(out, fn)
    return None

def pick_cover(d):
    out = os.path.join(d, "out")
    for fn in ["cover-final.png", "cover-16x9.png", "cover.png"]:
        p = os.path.join(out, fn)
        if os.path.isfile(p):
            return p
    for root, _, files in os.walk(d):
        for fn in files:
            if fn.lower() in ("cover-final.png", "cover-16x9.png"):
                return os.path.join(root, fn)
    return None

def main():
    entries = []
    for name in sorted(os.listdir(SRC)):
        d = os.path.join(SRC, name)
        if not os.path.isdir(d):
            continue
        e = parse_entry(name)
        if not e:
            continue
        v = pick_video(d)
        if not v:
            print("跳过(无成片):", name)
            continue
        e["video"] = v
        e["cover"] = pick_cover(d)
        entries.append(e)

    rows, manifest = [], []
    vdir = os.path.join(DST, "videos")
    cdir = os.path.join(DST, "covers")
    for e in entries:
        no, author, cipai = e["no"], e["author"], e["cipai"]
        base = f"{no}_{author}_{cipai}" if author else f"{no}_{cipai}"
        # 视频与封面统一按 base 命名
        vdst = os.path.join(vdir, base + ".mp4")
        shutil.copy2(e["video"], vdst)
        cover_rel = ""
        if e["cover"]:
            ext = os.path.splitext(e["cover"])[1] or ".png"
        cdst = os.path.join(cdir, base + ext)
        if e["cover"]:
            shutil.copy2(e["cover"], cdst)
            cover_rel = f"covers/{base}{ext}"
        size = os.path.getsize(vdst)
        rows.append({
            "no": no, "author": author, "cipai": cipai,
            "title": f"{author}·{cipai}" if author else cipai,
            "video": f"videos/{base}.mp4",
            "cover": cover_rel,
            "size_mb": round(size / 1048576, 1),
        })
        print(f"OK {no} {base} {size/1048576:.1f}MB")

    with open(os.path.join(DST, "manifest.json"), "w", encoding="utf-8") as f:
        json.dump({"name": "宋词三百首", "count": len(rows), "works": rows}, f, ensure_ascii=False, indent=2)
    print("共整理", len(rows), "篇 -> manifest.json")

if __name__ == "__main__":
    main()
