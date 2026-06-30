#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Cross-platform SVG -> PNG renderer with automatic backend fallback.

Tries, in order: rsvg-convert, inkscape, (macOS) qlmanage+sips, cairosvg.
CJK text + drop shadows render best with rsvg-convert / inkscape / qlmanage.

Usage (CLI):  python3 render_svg.py input.svg output.png [scale]
Usage (lib):  from render_svg import render_svg; render_svg("a.svg", "a.png")
"""
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile


def _viewbox(svg_path):
    """Return (w, h) from the SVG viewBox or width/height; fallback (1000, 700)."""
    with open(svg_path, "r", encoding="utf-8") as f:
        head = f.read(2000)
    m = re.search(r'viewBox\s*=\s*"([\d.\s,+-]+)"', head)
    if m:
        parts = re.split(r"[\s,]+", m.group(1).strip())
        if len(parts) == 4:
            return float(parts[2]), float(parts[3])
    w = re.search(r'\bwidth\s*=\s*"([\d.]+)', head)
    h = re.search(r'\bheight\s*=\s*"([\d.]+)', head)
    if w and h:
        return float(w.group(1)), float(h.group(1))
    return 1000.0, 700.0


def _png_size(path):
    with open(path, "rb") as f:
        head = f.read(24)
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", head[16:24])


def _has(cmd):
    return shutil.which(cmd) is not None


def render_svg(svg_path, out_png, scale=2.0):
    """Render svg_path to out_png. Returns out_png on success, raises on failure."""
    svg_path = os.path.abspath(svg_path)
    out_png = os.path.abspath(out_png)
    vbw, vbh = _viewbox(svg_path)
    W = max(1, round(vbw * scale))
    H = max(1, round(vbh * scale))

    # 1) rsvg-convert — best CJK + shadows, exact aspect
    if _has("rsvg-convert"):
        subprocess.run(["rsvg-convert", "-w", str(W), "-h", str(H), svg_path, "-o", out_png],
                       check=True)
        return out_png

    # 2) inkscape (v1+)
    if _has("inkscape"):
        subprocess.run(["inkscape", svg_path, "--export-type=png",
                        f"--export-filename={out_png}", f"--export-width={W}"],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        if os.path.exists(out_png):
            return out_png

    # 3) macOS Quick Look + sips crop (great CJK rendering)
    if _has("qlmanage") and _has("sips"):
        S = max(W, H)
        tmp = tempfile.mkdtemp()
        subprocess.run(["qlmanage", "-t", "-s", str(S), "-o", tmp, svg_path],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
        square = os.path.join(tmp, os.path.basename(svg_path) + ".png")
        if os.path.exists(square):
            sz = _png_size(square)
            side = sz[0] if sz else S
            ar = vbw / vbh
            if ar >= 1:
                cw, ch = side, round(side / ar)
            else:
                ch, cw = side, round(side * ar)
            subprocess.run(["sips", "-c", str(ch), str(cw), square, "--out", out_png],
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
            shutil.rmtree(tmp, ignore_errors=True)
            return out_png
        shutil.rmtree(tmp, ignore_errors=True)

    # 4) cairosvg (python; weaker CJK font handling — last resort)
    try:
        import cairosvg  # noqa
        cairosvg.svg2png(url=svg_path, write_to=out_png, output_width=W, output_height=H)
        return out_png
    except Exception:
        pass

    raise RuntimeError(
        "No SVG renderer found. Install one of: rsvg-convert (librsvg), inkscape, "
        "or cairosvg (pip install cairosvg). On macOS, qlmanage works out of the box."
    )


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("usage: render_svg.py input.svg output.png [scale]")
        sys.exit(2)
    s = float(sys.argv[3]) if len(sys.argv) > 3 else 2.0
    out = render_svg(sys.argv[1], sys.argv[2], s)
    print("rendered:", out, _png_size(out))
