"""Render one standalone SVG card per phrasal verb and update slides-data.js.

Previously, this script grouped 1-4 phrasal verbs onto a single slide SVG.
It now flattens all phrasal verbs via prompt_template.py so every phrasal verb
has its own separate, standalone image, SVG card, and image generation prompt.
"""

import json
import os
import re
import sys
from xml.sax.saxutils import escape

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from prompt_template import (  # noqa: E402
    BASE_DIR,
    STANDALONE_IMG_DIR,
    load_phrasal_verbs,
    write_prompts_manifest,
)

os.makedirs(STANDALONE_IMG_DIR, exist_ok=True)

THEMES = [  # main, dark, light-bg1, light-bg2, soft
    ("#1E8A5F", "#145C41", "#BDEBD3", "#F1FBF5", "#DFF5E9"),
    ("#E8590C", "#7A2E0E", "#FFC9A8", "#FFF1E8", "#FFE4D3"),
    ("#3B82F6", "#1E3A8A", "#BFD9FF", "#F0F6FF", "#DCEAFF"),
    ("#8B5CF6", "#4C1D95", "#D9C9FF", "#F6F1FF", "#EBE0FF"),
]
FONT = "'Segoe UI','Microsoft JhengHei',sans-serif"


def is_cjk(ch):
    return ord(ch) > 0x2E80


def cw(ch, fs):
    return fs * (1.0 if is_cjk(ch) else 0.52)


def parse_bold(text):
    parts = re.split(r"(\*\*.+?\*\*)", str(text or ""))
    segs = []
    for p in parts:
        if p.startswith("**") and p.endswith("**") and len(p) > 4:
            segs.append((p[2:-2], True))
        elif p:
            segs.append((p, False))
    return segs


def tokenize(segs):
    toks = []
    for text, b in segs:
        for m in re.finditer(r"[A-Za-z0-9'’\-\.,;:!?()/&%$]+| +|.", text):
            toks.append((m.group(0), b))
    return toks


def wrap(text, fs, width, max_lines=3):
    toks = tokenize(parse_bold(text))
    lines, cur, curw = [], [], 0.0
    for t, b in toks:
        w = sum(cw(c, fs) for c in t)
        if curw + w > width and cur and t.strip():
            lines.append(cur)
            cur, curw = [], 0.0
        if not cur and not t.strip():
            continue
        cur.append((t, b))
        curw += w
    if cur:
        lines.append(cur)
    return lines[:max_lines]


def text_block(x, y, lines, fs, color, bcolor, lh):
    out = []
    for i, line in enumerate(lines):
        spans = ""
        for t, b in line:
            if b:
                spans += f'<tspan font-weight="800" fill="{bcolor}">{escape(t)}</tspan>'
            else:
                spans += escape(t)
        out.append(
            f'<text x="{x}" y="{y + i * lh}" font-size="{fs}" fill="{color}" xml:space="preserve">{spans}</text>'
        )
    return "".join(out), len(lines)


def fit_size(text, base, maxw, minimum=14):
    fs = base
    while fs > minimum and sum(cw(c, fs) for c in str(text or "")) > maxw:
        fs -= 1
    return fs


def split_emojis(emoji_str):
    ems, buf = [], ""
    for ch in str(emoji_str or ""):
        if ch in "\u200d\ufe0f" or (buf and buf.endswith("\u200d")):
            buf += ch
        elif ch.strip():
            if buf:
                ems.append(buf)
            buf = ch
    if buf:
        ems.append(buf)
    return ems[:4] or ["💡"]


def render_standalone(record, img_rel=""):
    """Render a standalone 800x1000 SVG card for a single phrasal verb."""
    num = record["num"]
    slide_num = record["slide_num"]
    th = THEMES[(num - 1) % len(THEMES)]
    main, dark, bg1, bg2, soft = th

    defs = [
        f'<linearGradient id="hd" x1="0" y1="0" x2="1" y2="1">'
        f'<stop offset="0" stop-color="{main}"/><stop offset="1" stop-color="{dark}"/></linearGradient>',
        f'<linearGradient id="scene" x1="0" y1="0" x2="0" y2="1">'
        f'<stop offset="0" stop-color="{bg1}"/><stop offset="1" stop-color="{bg2}"/></linearGradient>',
        '<filter id="sh" x="-5%" y="-5%" width="110%" height="115%">'
        '<feDropShadow dx="0" dy="5" stdDeviation="6" flood-opacity="0.13"/></filter>',
        '<clipPath id="sceneClip"><rect x="36" y="138" width="728" height="410" rx="24"/></clipPath>',
    ]

    body = ['<rect width="800" height="1000" rx="28" fill="#FFFAF0"/>']

    # Compact top bar showing phrasal verb number & base headword
    body.append(
        '<rect x="36" y="30" width="728" height="88" rx="20" fill="url(#hd)" filter="url(#sh)"/>'
    )
    head_label = f'{record["word"]}  {record["ipa"]}'.strip()
    hfs = fit_size(head_label, 34, 520, 20)
    body.append(
        f'<text x="60" y="84" font-size="{hfs}" font-weight="800" fill="#fff">{escape(head_label)}</text>'
    )
    badge = f"#{num:04d} · Slide #{slide_num:03d}"
    body.append(
        f'<text x="740" y="80" text-anchor="end" font-size="16" font-weight="700" fill="#fff" opacity="0.88">{escape(badge)}</text>'
    )

    # Standalone visual scene frame (single phrasal verb only)
    body.append(
        '<g filter="url(#sh)"><rect x="36" y="138" width="728" height="410" rx="24" fill="#fff"/></g>'
    )
    body.append('<g clip-path="url(#sceneClip)">')
    body.append('<rect x="36" y="138" width="728" height="410" fill="url(#scene)"/>')

    if img_rel:
        img_name = os.path.basename(img_rel)
        body.append(
            f'<image href="{escape(img_name)}" x="36" y="138" width="728" height="410" preserveAspectRatio="xMidYMid slice"/>'
        )
    else:
        body.append('<circle cx="700" cy="200" r="46" fill="#fff" opacity="0.55"/>')
        body.append(
            f'<path d="M36 490 Q240 435 460 490 T764 480 V548 H36 Z" fill="{main}" opacity="0.22"/>'
        )
        ems = split_emojis(record["emojis"])
        n = len(ems)
        fs_e = min(132, int(640 / max(1, n) / 1.25))
        cy = 348 + fs_e * 0.34
        slot = 660 / n
        for k, e in enumerate(ems):
            cx = 70 + slot * (k + 0.5)
            ry = -fs_e * 0.1 if k % 2 else fs_e * 0.04
            body.append(
                f'<text x="{cx:.0f}" y="{cy + ry:.0f}" font-size="{fs_e}" text-anchor="middle">{escape(e)}</text>'
            )
            if k < n - 1:
                body.append(
                    f'<text x="{70 + slot * (k + 1):.0f}" y="{cy - fs_e * 0.14:.0f}" '
                    f'font-size="{max(22, fs_e // 3)}" font-weight="800" text-anchor="middle" fill="{main}">›</text>'
                )
        cap = record["caption"]
        if cap:
            cap_w = min(728, max(180, int(sum(cw(ch, 16) for ch in cap) + 36)))
            body.append(f'<rect x="36" y="138" width="{cap_w}" height="38" fill="{dark}"/>')
            body.append(
                f'<text x="54" y="163" font-size="16" font-weight="700" fill="#fff">{escape(cap)}</text>'
            )

    body.append("</g>")
    body.append(
        f'<rect x="36" y="138" width="728" height="410" rx="24" fill="none" stroke="{bg1}" stroke-width="3"/>'
    )

    # Standalone phrasal verb details panel
    body.append(
        '<g filter="url(#sh)"><rect x="36" y="568" width="728" height="316" rx="22" fill="#fff"/></g>'
    )
    tx, tw = 64, 672
    ty = 626

    phrase = record["phrase"]
    pfs = fit_size(phrase, 46, tw, 24)
    body.append(
        f'<text x="{tx}" y="{ty}" font-size="{pfs}" font-weight="800" fill="{dark}">{escape(phrase)}</text>'
    )
    ty += 18

    pos_zh = f'{record["pos"]} {record["zh"]}'.strip()
    mfs = fit_size(pos_zh, 20, tw - 36, 14)
    pw = int(sum(cw(ch, mfs) for ch in pos_zh) + 32)
    body.append(
        f'<rect x="{tx}" y="{ty}" width="{pw}" height="{mfs + 14}" rx="{(mfs + 14) // 2}" fill="{main}"/>'
    )
    body.append(
        f'<text x="{tx + 16}" y="{ty + mfs + 2}" font-size="{mfs}" font-weight="700" fill="#fff">{escape(pos_zh)}</text>'
    )

    syn = record["syn"]
    if syn:
        sfs = 15
        sw2 = int(sum(cw(ch, sfs) for ch in "≈ " + syn) + 26)
        if pw + 10 + sw2 <= tw:
            body.append(
                f'<rect x="{tx + pw + 10}" y="{ty}" width="{sw2}" height="{mfs + 14}" rx="{(mfs + 14) // 2}" fill="{soft}"/>'
            )
            body.append(
                f'<text x="{tx + pw + 23}" y="{ty + mfs + 2}" font-size="{sfs}" font-weight="700" fill="{dark}">≈ {escape(syn)}</text>'
            )

    ty += mfs + 32

    # Examples
    cur = ty
    efs = 17
    lh = 22
    for ex in record["examples"][:2]:
        en_lines = wrap(ex.get("en", ""), efs, tw - 28, 2)
        zh_lines = wrap(ex.get("zh", ""), efs - 2, tw - 28, 2)
        need = (len(en_lines) + len(zh_lines)) * lh + 16
        if cur + need > 872:
            break
        b1, _ = text_block(tx + 14, cur + efs + 4, en_lines, efs, "#222", main, lh)
        b2, _ = text_block(
            tx + 14, cur + efs + 4 + len(en_lines) * lh, zh_lines, efs - 2, "#555", main, lh
        )
        body.append(
            f'<rect x="{tx}" y="{cur - 4}" width="{tw}" height="{need - 4}" rx="12" fill="{soft}" opacity="0.58"/>'
            + b1
            + b2
        )
        cur += need + 4

    # Footer hook
    hook = "🧠 " + (record["hook"] or record["definition"])
    hook_fs = fit_size(hook, 16, 680, 12)
    body.append('<rect x="36" y="904" width="728" height="58" rx="18" fill="#FFE27A" filter="url(#sh)"/>')
    body.append(
        f'<text x="400" y="939" text-anchor="middle" font-size="{hook_fs}" font-weight="700" fill="#5A4300">{escape(hook)}</text>'
    )

    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1000" '
        f'width="800" height="1000" font-family="{FONT}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>'
    )


def main():
    records = load_phrasal_verbs()
    manifest_path = write_prompts_manifest(records)

    rendered = 0
    img_count = 0
    js_items = []

    for rec in records:
        png_rel = rec["image"]
        scene_rel = os.path.splitext(png_rel)[0] + "_scene.svg"
        if os.path.exists(os.path.join(BASE_DIR, png_rel)):
            img_rel = png_rel
            img_source = "AI Illustrated"
        elif os.path.exists(os.path.join(BASE_DIR, scene_rel)):
            img_rel = scene_rel
            img_source = "Vector Illustration"
        else:
            img_rel = ""
            img_source = ""

        has_img = bool(img_rel)
        if has_img:
            img_count += 1

        svg_abs = os.path.join(BASE_DIR, rec["svg"])
        svg = render_standalone(rec, img_rel=img_rel)
        with open(svg_abs, "w", encoding="utf-8") as fh:
            fh.write(svg)
        rendered += 1

        js_items.append(
            {
                "id": rec["id"],
                "num": rec["num"],
                "slideNum": rec["slide_num"],
                "word": rec["word"],
                "phrase": rec["phrase"],
                "pos": rec["pos"],
                "zh": rec["zh"],
                "syn": rec["syn"],
                "definition": rec["definition"],
                "example": rec["example_en"],
                "exampleZh": rec["example_zh"],
                "image": img_rel if has_img else rec["svg"],
                "standaloneImage": img_rel if has_img else rec["image"],
                "hasGeneratedImage": has_img,
                "imageSource": img_source,
                "revised": rec["svg"],
                "originalSlide": rec["original_slide"],
                "prompt": rec["prompt"],
            }
        )

    data_js_path = os.path.join(BASE_DIR, "data", "slides-data.js")
    payload = json.dumps(js_items, ensure_ascii=False)
    with open(data_js_path, "w", encoding="utf-8") as fh:
        fh.write(
            f"window.PHRASAL_VERBS = {payload};\n"
            f"window.PHRASE_SLIDES = window.PHRASAL_VERBS;\n"
        )

    print(
        f"Rendered {rendered} standalone phrasal verb cards "
        f"(embedded images: {img_count}, prompts manifest: {manifest_path})"
    )


if __name__ == "__main__":
    main()
