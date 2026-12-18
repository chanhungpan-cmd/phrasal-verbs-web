# PhraseMap — 1,010 Standalone Phrasal Verb Visual Cards

An interactive static web studio for learning **1,010 English phrasal verbs** with standalone visual scenes, bilingual (English / Traditional Chinese) definitions and examples, and Before & After comparison against the original grouped mind-map slides.

Currently includes **1,010 illustrated phrasal verb cards** (**21 custom AI illustrations** `#0001`–`#0021` + **989 custom flat-vector comic illustrations** `#0022`–`#1010`), alongside **1,010 standalone SVG cards** and **268 original slide scans**.

## Features

- **Main App (`index.html`)**:
  - **Mind-Map Gallery**: Search by phrasal verb, headword, definition, card `#`, or personal notes; filter by number range (`1–200`, …, `801–1010`), `🎨 Illustrated Only`, `★ Starred`, or `Hide Mastered`.
  - **Before & After Toggle**: Switch between the new meaning-matched illustrations and original grouped slides globally (`👁️ Show Originals`) or per card, plus one-click `⬇ PNG` / `⬇ SVG` download.
  - **Study Deck**: Flashcard review with keyboard shortcuts (`←` / `→`, `M` to mark mastered, `S` to star), original slide toggle, and personal memory notes saved in `localStorage`.
  - **Daily 10 Sprint**: Randomized 10-card review session with progress tracking.
- **Revised Preview (`preview-revised.html`)**: Side-by-side Before & After gallery focused specifically on all generated revised PNG illustrations.

## Folder Structure

```text
phrasal-verbs-web/
├── index.html                   # Main PhraseMap web application
├── preview-revised.html         # Before & After preview of revised PNGs
├── phrasemap-google-sites.html  # Single-file export for Google Sites
├── app.js                       # Gallery, Study Deck, Sprint, and Modal logic
├── styles.css                   # Theme and responsive layout styles
├── .gitignore                   # Ignores __pycache__, .env, OS artifacts
├── .nojekyll                    # Disables Jekyll processing on GitHub Pages
├── data/
│   ├── slides-data.js           # 1,010 phrasal verb records loaded by the web app
│   ├── phrasal-verb-prompts.json# Manifest of standalone image prompts
│   └── revised-json/            # Source batch_*.json slide definitions
├── images/
│   ├── hero-phrases.png         # Hero banner artwork
│   ├── phrasal-verbs/           # Standalone SVG cards (1,010), AI PNGs (21), & Vector Scenes (989)
│   ├── slides/                  # Original grouped slide scans (slide_001..268.png)
│   └── revised/                 # Revised grouped slide SVGs
└── tools/
    ├── prompt_template.py       # Diverse character cast & revision prompt template
    ├── generate_vector_scenes.py# Meaning-matched flat-vector comic SVG generator
    ├── generate_images.py       # Optional batch AI image-to-image generator (Gemini API)
    ├── render_slides.py         # Rebuilds SVG cards, prompts JSON, and slides-data.js
    └── build_google_sites.py    # Rebuilds phrasemap-google-sites.html
```

## Local Preview

Run a local static web server from the repository root:

```bash
python -m http.server 8000
```

Then open `http://localhost:8000/index.html` or `http://localhost:8000/preview-revised.html`.

## Refreshing or Regenerating Images

### Custom Meaning-Matched Vector Scenes (No API Key Required)
```powershell
python tools/generate_vector_scenes.py --overwrite
python tools/render_slides.py
```

### Optional AI Illustrations (Gemini API)
```powershell
$env:GEMINI_API_KEY="your-gemini-api-key"
python tools/generate_images.py
python tools/render_slides.py
```

`generate_images.py` automatically skips PNGs that already exist in `images/phrasal-verbs/`.

## Uploading to GitHub & Enabling GitHub Pages

### Option A: GitHub Desktop (Recommended if `git` CLI is not installed)
1. Open **GitHub Desktop** and choose **File → Add Local Repository...**.
2. Select the `phrasal-verbs-web` folder (and click **create a repository** if prompted).
3. Commit all files and click **Publish repository** to push to GitHub.

### Option B: Git CLI
```bash
git init
git add .
git commit -m "Initial commit: PhraseMap web app and assets"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo>.git
git push -u origin main
```

### Enable GitHub Pages
1. Open your repository on GitHub and go to **Settings → Pages**.
2. Under **Build and deployment → Source**, select **Deploy from a branch**.
3. Choose branch `main` and folder `/ (root)`, then click **Save**.
4. Your site will be live at `https://<your-username>.github.io/<your-repo>/` (with `.nojekyll` ensuring `data/`, `images/`, and all static files are served directly).
