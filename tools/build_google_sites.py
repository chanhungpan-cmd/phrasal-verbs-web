import base64, glob, gzip, json, os

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(BASE, "data", "revised-json")
OUT = os.path.join(BASE, "phrasemap-google-sites.html")

# Load all 268 slides
slides_map = {}
for f in sorted(glob.glob(os.path.join(SRC, "batch_*.json"))):
    for s in json.load(open(f, encoding="utf-8")):
        slides_map[int(s["num"])] = s

slides = [slides_map[k] for k in sorted(slides_map)]
assert len(slides) == 268, f"Expected 268 slides, got {len(slides)}"

svg1 = open(os.path.join(BASE, "images", "revised", "slide_001.svg"), encoding="utf-8").read()
css = open(os.path.join(BASE, "styles.css"), encoding="utf-8").read()

# Compress slides JSON + custom slide_001 SVG together into one compact gzip+base64 payload
payload = json.dumps({"slides": slides, "svg1": svg1}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
gz_b64 = base64.b64encode(gzip.compress(payload, 9)).decode("ascii")

EXTRA_CSS = """
.hero-svg-bg {
  position: absolute; inset: 0; width: 100%; height: 100%;
  background: radial-gradient(circle at 82% 32%, rgba(167,243,194,0.28) 0%, transparent 45%),
              radial-gradient(circle at 18% 80%, rgba(254,226,122,0.18) 0%, transparent 40%),
              linear-gradient(125deg, #143824 0%, #1d5737 55%, #2d7a4f 100%);
}
.hero-deco {
  position: absolute; right: 4%; top: 50%; transform: translateY(-50%);
  font-size: clamp(5rem, 11vw, 9rem); opacity: 0.16; pointer-events: none; user-select: none;
}
.slide-thumb { display: flex; align-items: center; justify-content: center; padding: 6px; background: #fffaf0; }
.slide-thumb svg { width: 100%; height: 100%; display: block; }
.study-img-frame svg, .modal-img-wrap svg { max-height: 68vh; width: auto; max-width: 100%; height: auto; display: block; margin: 0 auto; }
.slide-word-tag { font-weight: 700; color: var(--green-dark); }
.loading-msg { text-align: center; padding: 3rem 1rem; color: var(--ink-muted); font-weight: 600; }
"""

HTML = f"""<!DOCTYPE html>
<html lang="zh-Hant">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>PhraseMap — 268 Visual A–Z Phrasal Word Mind-Maps (Google Sites Edition)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,wght@0,600;0,700;1,600&family=Noto+Sans+TC:wght@400;500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet" />
  <style>
{css}
{EXTRA_CSS}
  </style>
</head>
<body>
  <header class="topbar">
    <div class="topbar-inner">
      <div class="brand">
        <span class="brand-icon">🐙</span>
        <div>
          <div class="brand-title">PhraseMap</div>
          <div class="brand-sub">268 Visual A–Z Phrasal Word Mind-Maps</div>
        </div>
      </div>

      <nav class="mode-tabs" role="tablist">
        <button class="mode-tab active" data-mode="gallery" role="tab">🗺️ Mind-Map Gallery</button>
        <button class="mode-tab" data-mode="study" role="tab">🃏 Study Deck</button>
        <button class="mode-tab" data-mode="sprint" role="tab">⚡ Daily 10 Sprint</button>
      </nav>

      <div class="progress-pill">
        <span class="progress-dot"></span>
        <span id="masteredCount">0</span> / <span id="totalCount">268</span> Mastered
      </div>
    </div>
  </header>

  <section class="hero" id="heroSection">
    <div class="hero-svg-bg"></div>
    <div class="hero-deco" aria-hidden="true">🐙🗺️✨</div>
    <div class="hero-content">
      <div class="hero-badge">268 Visual Mnemonic Mind-Maps · A–Z Core Words · Bilingual Examples</div>
      <h1>Master Phrasal Words<br />with <em>Visual Mind-Maps</em></h1>
      <p class="hero-desc">
        Study all <strong>268 illustrated visual mnemonic cards</strong> directly in Google Sites. Search by English word, phrasal verb, Chinese meaning, or slide #, star tricky phrases, or run a <strong>Daily 10-Card Sprint</strong>!
      </p>
      <div class="hero-actions">
        <button class="btn btn-primary" id="heroStudyBtn">🃏 Open Study Deck</button>
        <button class="btn btn-secondary" id="heroSprintBtn">⚡ Start Daily 10 Sprint</button>
      </div>
    </div>
  </section>

  <main class="container">
    <!-- MODE 1: GALLERY -->
    <section id="view-gallery" class="view active">
      <div class="controls-bar">
        <div class="search-box">
          <span class="search-icon">🔍</span>
          <input type="text" id="searchInput" placeholder="Search word, phrasal verb, Chinese meaning, slide #, or notes..." />
        </div>

        <div class="range-pills" id="rangePills">
          <button class="cat-pill active" data-range="all">All (268)</button>
          <button class="cat-pill" data-range="1-50">1–50</button>
          <button class="cat-pill" data-range="51-100">51–100</button>
          <button class="cat-pill" data-range="101-150">101–150</button>
          <button class="cat-pill" data-range="151-200">151–200</button>
          <button class="cat-pill" data-range="201-268">201–268</button>
        </div>

        <button class="btn-chip" id="onlyStarredBtn" data-active="false">★ Starred</button>
        <button class="btn-chip" id="onlyUnmasteredBtn" data-active="false">Hide Mastered</button>
      </div>

      <div class="results-meta" id="resultsMeta">Loading 268 visual mind-maps...</div>
      <div class="slides-grid" id="slidesGrid"><div class="loading-msg">Loading PhraseMap...</div></div>
      <div class="load-more-wrap">
        <button class="btn btn-outline hidden" id="loadMoreBtn">Load More Mind-Maps</button>
      </div>
    </section>

    <!-- MODE 2: STUDY DECK -->
    <section id="view-study" class="view">
      <div class="studio-header">
        <div>
          <h2>🃏 Visual Mind-Map Study Deck</h2>
          <p class="muted">Use <kbd>←</kbd> / <kbd>→</kbd> to browse, <kbd>M</kbd> to mark mastered, <kbd>S</kbd> to star for review.</p>
        </div>
        <div class="studio-controls">
          <button class="btn-chip" id="studyUnmasteredBtn" data-active="false">Unmastered Only</button>
          <button class="btn-chip" id="studyShuffleBtn">🔀 Shuffle</button>
        </div>
      </div>

      <div class="study-card-wrap">
        <div class="study-meta-bar">
          <span id="studyCounter" class="study-counter">Card 1 / 268</span>
          <div style="display:flex;gap:0.5rem;">
            <button class="btn-chip" id="studyStarBtn">☆ Star</button>
            <button class="btn btn-success" id="studyMasterBtn">✓ Mark Mastered</button>
          </div>
        </div>
        <div class="study-img-frame" id="studyImgFrame"></div>
        <div class="study-note-row">
          <input type="text" id="studyNoteInput" placeholder="📝 Add a quick keyword or memory note for this slide..." />
        </div>
      </div>

      <div class="study-nav">
        <button class="btn btn-outline" id="studyPrevBtn">← Previous</button>
        <button class="btn btn-primary" id="studyNextBtn">Next Card →</button>
      </div>
    </section>

    <!-- MODE 3: DAILY 10 SPRINT -->
    <section id="view-sprint" class="view">
      <div class="studio-header">
        <div>
          <h2>⚡ Daily 10-Card Memory Sprint</h2>
          <p class="muted">Review 10 unmastered mind-maps in a focused session. Rate each one as "Got It!" or "Review Again".</p>
        </div>
        <button class="btn btn-primary" id="newSprintBtn">🔄 New 10-Card Sprint</button>
      </div>
      <div class="sprint-progress-bar"><div class="sprint-progress-fill" id="sprintFill"></div></div>
      <div id="sprintStage"></div>
    </section>
  </main>

  <!-- Zoomable Lightbox Modal -->
  <div class="modal-backdrop hidden" id="slideModal" role="dialog" aria-modal="true">
    <div class="modal-dialog">
      <button class="modal-close" id="modalCloseBtn" aria-label="Close">✕</button>
      <div id="modalContent"></div>
    </div>
  </div>

  <footer class="footer">
    <p>PhraseMap · 268 Visual Mnemonic Mind-Maps · Self-Contained Google Sites Edition</p>
  </footer>

  <script>
  (async function () {{
    const PAYLOAD_B64 = "{gz_b64}";

    // Safe localStorage wrapper for sandboxed Google Sites iframes
    const memStore = {{}};
    const storage = {{
      get(k, fallback) {{
        try {{ const v = localStorage.getItem(k); return v !== null ? v : fallback; }}
        catch (_) {{ return k in memStore ? memStore[k] : fallback; }}
      }},
      set(k, v) {{
        memStore[k] = v;
        try {{ localStorage.setItem(k, v); }} catch (_) {{}}
      }}
    }};

    async function decodePayload(b64) {{
      const bin = atob(b64);
      const bytes = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
      const ds = new DecompressionStream("gzip");
      const stream = new Blob([bytes]).stream().pipeThrough(ds);
      const text = await new Response(stream).text();
      return JSON.parse(text);
    }}

    // ---- Client-side Visual Mnemonic SVG Renderer (matches render_slides.py) ----
    const THEMES = [
      ["#1E8A5F", "#145C41", "#BDEBD3", "#F1FBF5", "#DFF5E9"],
      ["#E8590C", "#7A2E0E", "#FFC9A8", "#FFF1E8", "#FFE4D3"],
      ["#3B82F6", "#1E3A8A", "#BFD9FF", "#F0F6FF", "#DCEAFF"],
      ["#8B5CF6", "#4C1D95", "#D9C9FF", "#F6F1FF", "#EBE0FF"]
    ];
    const HEADS = [
      ["#1E8A5F", "#145C41"], ["#2563EB", "#1E3A8A"], ["#7C3AED", "#4C1D95"],
      ["#DB2777", "#831843"], ["#0891B2", "#164E63"], ["#CA8A04", "#713F12"]
    ];
    const FONT = "'Segoe UI','Microsoft JhengHei','Noto Sans TC',sans-serif";
    const svgCache = new Map();
    let customSvg1 = "";

    function esc(s) {{
      return String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
    }}
    function isCjk(ch) {{ return ch.charCodeAt(0) > 0x2E80; }}
    function cw(ch, fs) {{ return fs * (isCjk(ch) ? 1.0 : 0.52); }}
    function strW(s, fs) {{ let w = 0; for (const ch of s) w += cw(ch, fs); return w; }}
    function fitSize(text, base, maxw, min = 14) {{
      let fs = base;
      while (fs > min && strW(text, fs) > maxw) fs -= 1;
      return fs;
    }}
    function parseBold(text) {{
      const parts = String(text || "").split(/(\\*\\*.+?\\*\\*)/g);
      const segs = [];
      for (const p of parts) {{
        if (p.startsWith("**") && p.endsWith("**") && p.length > 4) segs.push([p.slice(2, -2), true]);
        else if (p) segs.push([p, false]);
      }}
      return segs;
    }}
    function wrap(text, fs, width, maxLines = 2) {{
      const segs = parseBold(text);
      const toks = [];
      for (const [t, b] of segs) {{
        const matches = t.match(/[A-Za-z0-9'’\\-.,;:!?()/&%$]+| +|./g) || [];
        for (const m of matches) toks.push([m, b]);
      }}
      const lines = [];
      let cur = [], curw = 0;
      for (const [t, b] of toks) {{
        const w = strW(t, fs);
        if (curw + w > width && cur.length && t.trim()) {{
          lines.push(cur); cur = []; curw = 0;
        }}
        if (!cur.length && !t.trim()) continue;
        cur.push([t, b]); curw += w;
      }}
      if (cur.length) lines.push(cur);
      return lines.slice(0, maxLines);
    }}
    function textBlock(x, y, lines, fs, color, bcolor, lh) {{
      return lines.map((line, i) => {{
        const spans = line.map(([t, b]) => b ? `<tspan font-weight="800" fill="${{bcolor}}">${{esc(t)}}</tspan>` : esc(t)).join("");
        return `<text x="${{x}}" y="${{y + i * lh}}" font-size="${{fs}}" fill="${{color}}" xml:space="preserve">${{spans}}</text>`;
      }}).join("");
    }}
    function splitEmojis(str) {{
      const ems = []; let buf = "";
      for (const ch of String(str || "")) {{
        if (ch === "\\u200d" || ch === "\\ufe0f" || (buf && buf.endsWith("\\u200d"))) buf += ch;
        else if (ch.trim()) {{ if (buf) ems.push(buf); buf = ch; }}
      }}
      if (buf) ems.push(buf);
      return ems.length ? ems.slice(0, 4) : ["💡"];
    }}

    function renderCard(num, idx, x, y, w, h, c, th) {{
      const [main, dark, bg1, bg2, soft] = th;
      const uid = `s${{num}}c${{idx}}`;
      const wide = w > 500;
      const sw = wide ? 250 : w;
      const sh = wide ? h : Math.floor(h * (h < 400 ? 0.42 : 0.50));
      const sx = x, sy = y;
      const tx = wide ? x + sw + 16 : x + 16;
      const tw = wide ? w - sw - 28 : w - 32;
      const defs = `<linearGradient id="g${{uid}}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${{bg1}}"/><stop offset="1" stop-color="${{bg2}}"/></linearGradient><clipPath id="k${{uid}}"><rect x="${{x}}" y="${{y}}" width="${{w}}" height="${{h}}" rx="22"/></clipPath>`;

      const ems = splitEmojis(c.emojis);
      const n = ems.length;
      const fsE = Math.min(Math.floor(sh * 0.46), Math.floor((sw - 20) / n / 1.15), 92);
      const capH = 30;
      const cy = sy + (sh - capH) / 2 + fsE * 0.36 + 4;
      const slot = sw / n;
      let emojiSvg = "";
      ems.forEach((e, k) => {{
        const cx = Math.round(sx + slot * (k + 0.5));
        const ry = k % 2 ? -fsE * 0.12 : fsE * 0.04;
        emojiSvg += `<text x="${{cx}}" y="${{Math.round(cy + ry)}}" font-size="${{fsE}}" text-anchor="middle">${{esc(e)}}</text>`;
        if (k < n - 1) {{
          emojiSvg += `<text x="${{Math.round(sx + slot * (k + 1))}}" y="${{Math.round(cy - fsE * 0.15)}}" font-size="${{Math.max(16, Math.floor(fsE / 3))}}" font-weight="800" text-anchor="middle" fill="${{main}}">›</text>`;
        }}
      }});

      const cap = c.caption || "";
      const capW = Math.min(sw, Math.max(120, cap.length * 15 + 30));
      let ty = wide ? y + 44 : y + sh + 36;
      const phrase = c.phrase || "";
      const pTitleFs = fitSize(phrase, h > 400 ? 36 : 28, tw);
      let body = `<g filter="url(#sh${{num}})"><rect x="${{x}}" y="${{y}}" width="${{w}}" height="${{h}}" rx="22" fill="#fff"/></g>`;
      body += `<g clip-path="url(#k${{uid}})">`;
      body += `<rect x="${{sx}}" y="${{sy}}" width="${{sw}}" height="${{sh}}" fill="url(#g${{uid}})"/>`;
      body += `<circle cx="${{sx + sw - 30}}" cy="${{sy + 40}}" r="26" fill="#fff" opacity="0.55"/>`;
      body += `<path d="M${{sx}} ${{sy + sh - 22}} Q${{sx + sw * 0.3}} ${{sy + sh - 44}} ${{sx + sw * 0.6}} ${{sy + sh - 22}} T${{sx + sw}} ${{sy + sh - 24}} V${{sy + sh}} H${{sx}} Z" fill="${{main}}" opacity="0.22"/>`;
      body += emojiSvg;
      body += `<rect x="${{sx}}" y="${{sy}}" width="${{capW}}" height="${{capH}}" fill="${{dark}}"/>`;
      body += `<text x="${{sx + 12}}" y="${{sy + 21}}" font-size="14" font-weight="700" fill="#fff">${{esc(cap)}}</text>`;
      body += `</g><rect x="${{x}}" y="${{y}}" width="${{w}}" height="${{h}}" rx="22" fill="none" stroke="${{bg1}}" stroke-width="3"/>`;
      body += `<text x="${{tx}}" y="${{ty}}" font-size="${{pTitleFs}}" font-weight="800" fill="${{dark}}">${{esc(phrase)}}</text>`;

      ty += 14;
      const pos = `${{c.pos || ""}} ${{c.zh || ""}}`.trim();
      const pfs = fitSize(pos, 18, tw - 28, 13);
      const pw = Math.floor(strW(pos, pfs) + 28);
      body += `<rect x="${{tx}}" y="${{ty}}" width="${{pw}}" height="${{pfs + 12}}" rx="${{Math.floor((pfs + 12) / 2)}}" fill="${{main}}"/>`;
      body += `<text x="${{tx + 14}}" y="${{ty + pfs + 1}}" font-size="${{pfs}}" font-weight="700" fill="#fff">${{esc(pos)}}</text>`;

      const syn = c.syn || "";
      if (syn && pw + 20 < tw - 60) {{
        const sfs = 13;
        const sw2 = Math.floor(strW("≈ " + syn, sfs) + 22);
        if (pw + 8 + sw2 <= tw) {{
          body += `<rect x="${{tx + pw + 8}}" y="${{ty}}" width="${{sw2}}" height="${{pfs + 12}}" rx="${{Math.floor((pfs + 12) / 2)}}" fill="${{soft}}"/>`;
          body += `<text x="${{tx + pw + 19}}" y="${{ty + pfs + 1}}" font-size="${{sfs}}" font-weight="700" fill="${{dark}}">≈ ${{esc(syn)}}</text>`;
        }}
      }}
      ty += pfs + 26;

      const avail = y + h - ty - 10;
      const ex = (c.examples || []).slice(0, 2);
      const efs = h < 400 ? 14 : 15;
      const lh = efs + 3;
      let cur = ty + 4, used = 0;
      for (const e of ex) {{
        const en = wrap(e.en || "", efs, tw - 20, 2);
        const zh = wrap(e.zh || "", efs - 1, tw - 20, 2);
        const need = (en.length + zh.length) * lh + 12;
        if (used + need > avail) break;
        const b1 = textBlock(tx + 8, cur + efs + 2, en, efs, "#222", main, lh);
        const b2 = textBlock(tx + 8, cur + efs + 2 + en.length * lh, zh, efs - 1, "#666", main, lh);
        body += `<rect x="${{tx}}" y="${{cur - 4}}" width="${{tw}}" height="${{need - 2}}" rx="10" fill="${{soft}}" opacity="0.55"/>${{b1}}${{b2}}`;
        cur += need + 2; used += need + 2;
      }}
      return [defs, body];
    }}

    function renderSlideSvg(s) {{
      if (svgCache.has(s.num)) return svgCache.get(s.num);
      if (s.num === 1 && customSvg1) {{
        svgCache.set(1, customSvg1);
        return customSvg1;
      }}
      const num = s.num;
      const word = s.word || "";
      const hs = HEADS[Math.floor(num / 3) % HEADS.length];
      const cards = (s.cards || []).slice(0, 4);
      const n = Math.max(1, cards.length);

      let defs = `<linearGradient id="hd${{num}}" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="${{hs[0]}}"/><stop offset="1" stop-color="${{hs[1]}}"/></linearGradient><filter id="sh${{num}}" x="-5%" y="-5%" width="110%" height="115%"><feDropShadow dx="0" dy="5" stdDeviation="6" flood-opacity="0.13"/></filter>`;
      let body = `<rect width="800" height="1000" rx="28" fill="#FFFAF0"/>`;
      body += `<rect x="36" y="30" width="728" height="168" rx="24" fill="url(#hd${{num}})" filter="url(#sh${{num}})"/>`;
      const wfs = fitSize(word, 72, 520, 38);
      body += `<text x="64" y="108" font-size="${{wfs}}" font-weight="800" fill="#fff">${{esc(word)}}</text>`;
      body += `<text x="744" y="62" text-anchor="end" font-size="15" font-weight="700" fill="#fff" opacity="0.8">#${{String(num).padStart(3, "0")}}</text>`;
      const meta = `${{s.ipa || ""}}  ·  ${{s.meaning || ""}}`;
      const mfs = fitSize(meta, 19, 672, 13);
      body += `<text x="64" y="142" font-size="${{mfs}}" fill="#fff" opacity="0.92">${{esc(meta)}}</text>`;
      const hook = "🧠 " + (s.hook || "");
      const hfs = fitSize(hook, 16, 650, 12);
      body += `<rect x="64" y="156" width="672" height="30" rx="15" fill="#FFE27A"/>`;
      body += `<text x="400" y="177" text-anchor="middle" font-size="${{hfs}}" font-weight="700" fill="#5A4300">${{esc(hook)}}</text>`;

      const top = 218, bottom = 858, gap = 16;
      const rows = n > 1 ? Math.floor((n + 1) / 2) : 1;
      const rh = (bottom - top - gap * (rows - 1)) / rows;
      cards.forEach((c, i) => {{
        const th = THEMES[i % 4];
        const r = Math.floor(i / 2), col = i % 2;
        const x = (n === 1 || (n % 2 === 1 && i === n - 1)) ? 36 : 36 + col * 376;
        const w = (n === 1 || (n % 2 === 1 && i === n - 1)) ? 728 : 352;
        const y = Math.floor(top + r * (rh + gap));
        const [cd, cb] = renderCard(num, i, x, y, w, Math.floor(rh), c, th);
        defs += cd; body += cb;
      }});

      const rel = (s.related || []).slice(0, 4);
      if (rel.length) {{
        body += `<g transform="translate(36,874)"><rect width="728" height="100" rx="20" fill="#fff" stroke="#E4DCCB" stroke-width="2" filter="url(#sh${{num}})"/>`;
        body += `<rect x="18" y="12" width="110" height="26" rx="13" fill="#FFF0C2"/><text x="73" y="30" text-anchor="middle" font-size="14" font-weight="700" fill="#5A4300">🔗 相關片語</text>`;
        rel.forEach((rr, k) => {{
          const cx = 24 + (k % 2) * 366;
          const cy = 62 + Math.floor(k / 2) * 26;
          const txt = `${{rr.en || ""}}  ${{rr.zh || ""}}`;
          const fs = fitSize(txt, 15, 340, 11);
          body += `<text x="${{cx}}" y="${{cy}}" font-size="${{fs}}" font-weight="700" fill="${{THEMES[k % 4][0]}}">${{esc(rr.en || "")}} <tspan font-weight="400" fill="#555">${{esc(rr.zh || "")}}</tspan></text>`;
        }});
        body += `</g>`;
      }}

      const svg = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 800 1000" font-family="${{FONT}}"><defs>${{defs}}</defs>${{body}}</svg>`;
      svgCache.set(num, svg);
      return svg;
    }}

    // ---- Load Payload & Init App ----
    const data = await decodePayload(PAYLOAD_B64);
    customSvg1 = data.svg1 || "";
    const SLIDES = data.slides.map((s) => ({{
      ...s,
      id: `slide-${{String(s.num).padStart(3, "0")}}`,
      searchText: [
        String(s.num), s.word, s.meaning, s.hook,
        ...(s.cards || []).flatMap((c) => [c.phrase, c.zh, c.syn || ""]),
        ...(s.related || []).flatMap((r) => [r.en, r.zh])
      ].join(" ").toLowerCase()
    }}));

    const MASTER_KEY = "phrasemap_gs_mastered_v1";
    const STAR_KEY = "phrasemap_gs_starred_v1";
    const NOTE_KEY = "phrasemap_gs_notes_v1";

    let mastered = new Set(JSON.parse(storage.get(MASTER_KEY, "[]")));
    let starred = new Set(JSON.parse(storage.get(STAR_KEY, "[]")));
    let notes = JSON.parse(storage.get(NOTE_KEY, "{{}}"));

    let currentMode = "gallery";
    let activeRange = "all";
    let onlyStarred = false;
    let onlyUnmastered = false;
    let visibleLimit = 36;
    let studyList = [...SLIDES];
    let studyIdx = 0;
    let studyUnmasteredOnly = false;
    let sprintQueue = [];
    let sprintDone = 0;

    const slidesGrid = document.getElementById("slidesGrid");
    const resultsMeta = document.getElementById("resultsMeta");
    const searchInput = document.getElementById("searchInput");
    const loadMoreBtn = document.getElementById("loadMoreBtn");
    const masteredCountEl = document.getElementById("masteredCount");
    const totalCountEl = document.getElementById("totalCount");
    const slideModal = document.getElementById("slideModal");
    const modalContent = document.getElementById("modalContent");

    function saveState() {{
      storage.set(MASTER_KEY, JSON.stringify([...mastered]));
      storage.set(STAR_KEY, JSON.stringify([...starred]));
      storage.set(NOTE_KEY, JSON.stringify(notes));
      masteredCountEl.textContent = mastered.size;
      totalCountEl.textContent = SLIDES.length;
    }}

    function getFiltered() {{
      const q = searchInput.value.trim().toLowerCase();
      return SLIDES.filter((s) => {{
        if (activeRange !== "all") {{
          const [lo, hi] = activeRange.split("-").map(Number);
          if (s.num < lo || s.num > hi) return false;
        }}
        if (onlyStarred && !starred.has(s.id)) return false;
        if (onlyUnmastered && mastered.has(s.id)) return false;
        if (!q) return true;
        const note = (notes[s.id] || "").toLowerCase();
        return s.searchText.includes(q) || note.includes(q);
      }});
    }}

    function renderGallery() {{
      const list = getFiltered();
      resultsMeta.textContent = `Showing ${{Math.min(visibleLimit, list.length)}} of ${{list.length}} visual mind-maps`;
      slidesGrid.innerHTML = "";
      const frag = document.createDocumentFragment();

      list.slice(0, visibleLimit).forEach((s) => {{
        const isM = mastered.has(s.id);
        const isS = starred.has(s.id);
        const card = document.createElement("article");
        card.className = "slide-card" + (isM ? " mastered" : "");
        card.innerHTML = `
          <div class="slide-thumb">
            ${{renderSlideSvg(s)}}
            <span class="num-badge">#${{s.num}}</span>
            <div class="status-badges">
              ${{isS ? `<span class="star-badge">★</span>` : ""}}
              ${{isM ? `<span class="master-badge">✓</span>` : ""}}
            </div>
          </div>
          <div class="slide-footer">
            <span class="slide-word-tag">#${{s.num}} ${{esc(s.word)}}</span>
            <span style="color:var(--green-dark);font-weight:600;">${{notes[s.id] ? `📝 ${{esc(notes[s.id].slice(0, 18))}}` : "Click to zoom"}}</span>
          </div>
        `;
        card.addEventListener("click", () => openModal(s));
        frag.appendChild(card);
      }});

      slidesGrid.appendChild(frag);
      loadMoreBtn.classList.toggle("hidden", visibleLimit >= list.length);
    }}

    function openModal(s) {{
      const isM = mastered.has(s.id);
      const isS = starred.has(s.id);
      modalContent.innerHTML = `
        <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;padding-right:2.5rem;flex-wrap:wrap;gap:0.5rem;">
          <h2 style="font-family:'Fraunces',serif;color:var(--green-dark);">#${{s.num}} ${{esc(s.word)}}</h2>
          <div style="display:flex;gap:0.5rem;flex-wrap:wrap;">
            <button class="btn-chip" id="mDownloadBtn">⬇ SVG</button>
            <button class="btn-chip" id="mStarBtn">${{isS ? "★ Starred" : "☆ Star"}}</button>
            <button class="btn btn-success ${{isM ? "is-mastered" : ""}}" id="mMasterBtn">${{isM ? "✓ Mastered" : "✓ Mark Mastered"}}</button>
          </div>
        </div>
        <div class="modal-img-wrap">${{renderSlideSvg(s)}}</div>
        <div style="display:flex;gap:0.75rem;align-items:center;flex-wrap:wrap;">
          <input type="text" id="mNoteInput" value="${{esc(notes[s.id] || "")}}" placeholder="📝 Add keyword or personal memory note..." style="flex:1;padding:0.65rem 0.9rem;border:1px solid var(--border);border-radius:10px;font-family:inherit;" />
          <button class="btn btn-outline" id="mPrevBtn">← Prev</button>
          <button class="btn btn-outline" id="mNextBtn">Next →</button>
        </div>
      `;

      document.getElementById("mDownloadBtn").addEventListener("click", () => {{
        const blob = new Blob([renderSlideSvg(s)], {{ type: "image/svg+xml;charset=utf-8" }});
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url; a.download = `slide_${{String(s.num).padStart(3, "0")}}_${{s.word}}.svg`;
        a.click();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      }});
      document.getElementById("mStarBtn").addEventListener("click", (e) => {{
        if (starred.has(s.id)) starred.delete(s.id); else starred.add(s.id);
        saveState();
        e.target.textContent = starred.has(s.id) ? "★ Starred" : "☆ Star";
        renderGallery();
      }});
      document.getElementById("mMasterBtn").addEventListener("click", (e) => {{
        if (mastered.has(s.id)) mastered.delete(s.id); else mastered.add(s.id);
        saveState();
        const nowM = mastered.has(s.id);
        e.target.textContent = nowM ? "✓ Mastered" : "✓ Mark Mastered";
        e.target.classList.toggle("is-mastered", nowM);
        renderGallery();
      }});
      document.getElementById("mNoteInput").addEventListener("input", (e) => {{
        notes[s.id] = e.target.value; saveState(); renderGallery();
      }});
      document.getElementById("mPrevBtn").addEventListener("click", () => openModal(SLIDES[(s.num - 2 + SLIDES.length) % SLIDES.length]));
      document.getElementById("mNextBtn").addEventListener("click", () => openModal(SLIDES[s.num % SLIDES.length]));
      slideModal.classList.remove("hidden");
    }}

    function rebuildStudy() {{
      studyList = studyUnmasteredOnly ? SLIDES.filter((s) => !mastered.has(s.id)) : [...SLIDES];
      if (!studyList.length) studyList = [...SLIDES];
      studyIdx = 0; renderStudy();
    }}

    function renderStudy() {{
      const s = studyList[studyIdx];
      if (!s) return;
      document.getElementById("studyCounter").textContent = `Card ${{studyIdx + 1}} / ${{studyList.length}} (#${{s.num}} ${{s.word}})`;
      document.getElementById("studyImgFrame").innerHTML = renderSlideSvg(s);
      document.getElementById("studyNoteInput").value = notes[s.id] || "";
      document.getElementById("studyStarBtn").textContent = starred.has(s.id) ? "★ Starred" : "☆ Star";
      const mBtn = document.getElementById("studyMasterBtn");
      const isM = mastered.has(s.id);
      mBtn.textContent = isM ? "✓ Mastered" : "✓ Mark Mastered";
      mBtn.classList.toggle("is-mastered", isM);
    }}

    function startSprint() {{
      const pool = SLIDES.filter((s) => !mastered.has(s.id));
      const src = pool.length >= 10 ? pool : SLIDES;
      sprintQueue = [...src].sort(() => Math.random() - 0.5).slice(0, 10);
      sprintDone = 0; renderSprint();
    }}

    function renderSprint() {{
      const fill = document.getElementById("sprintFill");
      const stage = document.getElementById("sprintStage");
      fill.style.width = `${{(sprintDone / 10) * 100}}%`;
      if (!sprintQueue.length) {{
        stage.innerHTML = `<div class="study-card-wrap" style="text-align:center;padding:3rem 1.5rem;"><div style="font-size:3rem;margin-bottom:0.5rem;">🎉</div><h2 style="font-family:'Fraunces',serif;color:var(--green-dark);margin-bottom:0.5rem;">Daily 10 Sprint Complete!</h2><p class="muted" style="margin-bottom:1.25rem;">Awesome job! You reviewed 10 phrasal word mind-maps.</p><button class="btn btn-primary" id="sprintAgainBtn">Start Another 10-Card Sprint</button></div>`;
        document.getElementById("sprintAgainBtn").addEventListener("click", startSprint);
        return;
      }}
      const s = sprintQueue[0];
      stage.innerHTML = `
        <div class="study-card-wrap">
          <div class="study-meta-bar"><span class="study-counter">Sprint Progress: ${{sprintDone}} / 10 Mastered · #${{s.num}} ${{esc(s.word)}}</span></div>
          <div class="study-img-frame">${{renderSlideSvg(s)}}</div>
          <div style="display:flex;justify-content:center;gap:1rem;margin-top:1.1rem;flex-wrap:wrap;">
            <button class="btn btn-outline" id="spAgainBtn">🔁 Review Again Later</button>
            <button class="btn btn-success" id="spGotItBtn">✓ Got It! (Mark Mastered)</button>
          </div>
        </div>
      `;
      document.getElementById("spAgainBtn").addEventListener("click", () => {{ sprintQueue.push(sprintQueue.shift()); renderSprint(); }});
      document.getElementById("spGotItBtn").addEventListener("click", () => {{
        mastered.add(s.id); saveState(); sprintQueue.shift(); sprintDone += 1; renderSprint(); renderGallery();
      }});
    }}

    function switchMode(mode) {{
      currentMode = mode;
      document.querySelectorAll(".mode-tab").forEach((t) => t.classList.toggle("active", t.dataset.mode === mode));
      document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === `view-${{mode}}`));
      document.getElementById("heroSection").classList.toggle("hidden", mode !== "gallery");
      if (mode === "study") renderStudy();
      if (mode === "sprint" && !sprintQueue.length && sprintDone === 0) startSprint();
    }}

    document.querySelectorAll(".mode-tab").forEach((t) => t.addEventListener("click", () => switchMode(t.dataset.mode)));
    document.getElementById("heroStudyBtn").addEventListener("click", () => switchMode("study"));
    document.getElementById("heroSprintBtn").addEventListener("click", () => switchMode("sprint"));
    document.querySelectorAll(".cat-pill").forEach((p) => p.addEventListener("click", () => {{
      document.querySelectorAll(".cat-pill").forEach((x) => x.classList.remove("active"));
      p.classList.add("active"); activeRange = p.dataset.range; visibleLimit = 36; renderGallery();
    }}));
    searchInput.addEventListener("input", () => {{ visibleLimit = 36; renderGallery(); }});
    document.getElementById("onlyStarredBtn").addEventListener("click", (e) => {{
      onlyStarred = !onlyStarred; e.target.dataset.active = String(onlyStarred); visibleLimit = 36; renderGallery();
    }});
    document.getElementById("onlyUnmasteredBtn").addEventListener("click", (e) => {{
      onlyUnmastered = !onlyUnmastered; e.target.dataset.active = String(onlyUnmastered); visibleLimit = 36; renderGallery();
    }});
    loadMoreBtn.addEventListener("click", () => {{ visibleLimit += 36; renderGallery(); }});

    document.getElementById("studyPrevBtn").addEventListener("click", () => {{ studyIdx = (studyIdx - 1 + studyList.length) % studyList.length; renderStudy(); }});
    document.getElementById("studyNextBtn").addEventListener("click", () => {{ studyIdx = (studyIdx + 1) % studyList.length; renderStudy(); }});
    document.getElementById("studyShuffleBtn").addEventListener("click", () => {{ studyList.sort(() => Math.random() - 0.5); studyIdx = 0; renderStudy(); }});
    document.getElementById("studyUnmasteredBtn").addEventListener("click", (e) => {{
      studyUnmasteredOnly = !studyUnmasteredOnly; e.target.dataset.active = String(studyUnmasteredOnly); rebuildStudy();
    }});
    document.getElementById("studyStarBtn").addEventListener("click", () => {{
      const s = studyList[studyIdx]; if (!s) return;
      if (starred.has(s.id)) starred.delete(s.id); else starred.add(s.id);
      saveState(); renderStudy(); renderGallery();
    }});
    document.getElementById("studyMasterBtn").addEventListener("click", () => {{
      const s = studyList[studyIdx]; if (!s) return;
      if (mastered.has(s.id)) mastered.delete(s.id); else mastered.add(s.id);
      saveState(); renderStudy(); renderGallery();
    }});
    document.getElementById("studyNoteInput").addEventListener("input", (e) => {{
      const s = studyList[studyIdx]; if (!s) return;
      notes[s.id] = e.target.value; saveState(); renderGallery();
    }});
    document.getElementById("newSprintBtn").addEventListener("click", startSprint);

    document.getElementById("modalCloseBtn").addEventListener("click", () => slideModal.classList.add("hidden"));
    slideModal.addEventListener("click", (e) => {{ if (e.target === slideModal) slideModal.classList.add("hidden"); }});
    document.addEventListener("keydown", (e) => {{
      if (e.target.tagName === "INPUT") return;
      if (e.key === "Escape") slideModal.classList.add("hidden");
      if (currentMode === "study" && slideModal.classList.contains("hidden")) {{
        if (e.key === "ArrowRight") {{ studyIdx = (studyIdx + 1) % studyList.length; renderStudy(); }}
        if (e.key === "ArrowLeft") {{ studyIdx = (studyIdx - 1 + studyList.length) % studyList.length; renderStudy(); }}
        if (e.key.toLowerCase() === "m") document.getElementById("studyMasterBtn").click();
        if (e.key.toLowerCase() === "s") document.getElementById("studyStarBtn").click();
      }}
    }});

    saveState();
    renderGallery();
  }})();
  </script>
</body>
</html>
"""

with open(OUT, "w", encoding="utf-8") as fh:
    fh.write(HTML)

print(f"Built {OUT}")
print(f"File size: {os.path.getsize(OUT):,} bytes ({os.path.getsize(OUT)/1024:.1f} KB)")
