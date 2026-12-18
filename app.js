(function () {
  const SLIDES = window.PHRASAL_VERBS || window.PHRASE_SLIDES || [];
  const MASTER_KEY = "phrasemap_mastered_v1";
  const STAR_KEY = "phrasemap_starred_v1";
  const NOTE_KEY = "phrasemap_notes_v1";

  let mastered = new Set(JSON.parse(localStorage.getItem(MASTER_KEY) || "[]"));
  let starred = new Set(JSON.parse(localStorage.getItem(STAR_KEY) || "[]"));
  let notes = JSON.parse(localStorage.getItem(NOTE_KEY) || "{}");

  let currentMode = "gallery";
  let activeRange = "all";
  let onlyRevised = false;
  let showOriginalsAll = false;
  let perCardOrig = {};
  let onlyStarred = false;
  let onlyUnmastered = false;
  let visibleLimit = 48;
  let useRevised = true;
  let studyShowOrig = false;

  function getSlideImg(s, preferOriginal = false) {
    if (preferOriginal && s.originalSlide) return s.originalSlide;
    if (s.hasGeneratedImage && s.standaloneImage) return s.standaloneImage;
    if (useRevised && s.revised) return s.revised + "?v=3";
    return s.image;
  }

  function getImgExt(path) {
    const lower = String(path || "").toLowerCase();
    if (lower.endsWith(".svg")) return "svg";
    if (lower.endsWith(".jpg") || lower.endsWith(".jpeg")) return "jpg";
    return "png";
  }

  function escapeHtml(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function buildCaptionHtml(s) {
    const posZh = [s.pos, s.zh].filter(Boolean).join(" ").trim();
    const synHtml = s.syn ? `<span class="caption-pill soft">≈ ${escapeHtml(s.syn)}</span>` : "";
    const exHtml = (s.example || s.exampleZh)
      ? `<div class="flashcard-example">
          ${s.example ? `<div class="flashcard-example-en">${escapeHtml(s.example)}</div>` : ""}
          ${s.exampleZh ? `<div class="flashcard-example-zh">${escapeHtml(s.exampleZh)}</div>` : ""}
        </div>`
      : "";
    const creditHtml = (s.imageSource && s.imageSource !== "AI Illustrated" && s.imageSource !== "Vector Illustration")
      ? `<div class="flashcard-credit">Photo: ${escapeHtml(s.imageSource)} (Wikimedia / Wikipedia, Free License)</div>`
      : "";
    return `
      <div class="flashcard-caption">
        <div class="flashcard-caption-head">
          <span class="flashcard-caption-phrase">${escapeHtml(getCardTitle(s))}</span>
          ${posZh ? `<span class="caption-pill">${escapeHtml(posZh)}</span>` : ""}
          ${synHtml}
        </div>
        ${exHtml}
        ${creditHtml}
      </div>
    `;
  }

  function getCardTitle(s) {
    return s.phrase ? s.phrase : `Mind-Map #${s.num}`;
  }

  // Study deck state
  let studyList = [...SLIDES];
  let studyIdx = 0;
  let studyUnmasteredOnly = false;

  // Sprint state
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

  function saveState() {
    localStorage.setItem(MASTER_KEY, JSON.stringify([...mastered]));
    localStorage.setItem(STAR_KEY, JSON.stringify([...starred]));
    localStorage.setItem(NOTE_KEY, JSON.stringify(notes));
    masteredCountEl.textContent = mastered.size;
    totalCountEl.textContent = SLIDES.length;
  }

  function getFiltered() {
    const q = searchInput.value.trim().toLowerCase();
    return SLIDES.filter((s) => {
      if (activeRange !== "all") {
        const [lo, hi] = activeRange.split("-").map(Number);
        if (s.num < lo || s.num > hi) return false;
      }
      if (onlyRevised && !s.hasGeneratedImage) return false;
      if (onlyStarred && !starred.has(s.id)) return false;
      if (onlyUnmastered && mastered.has(s.id)) return false;
      if (!q) return true;
      const note = (notes[s.id] || "").toLowerCase();
      const hay = [
        String(s.num),
        s.slideNum ? String(s.slideNum) : "",
        s.word || "",
        s.phrase || "",
        s.definition || "",
        s.zh || "",
        s.syn || "",
        note
      ].join(" ").toLowerCase();
      return hay.includes(q);
    });
  }

  function renderGallery() {
    const list = getFiltered();
    resultsMeta.textContent = `Showing ${Math.min(visibleLimit, list.length)} of ${list.length} phrasal verbs`;
    slidesGrid.innerHTML = "";
    const frag = document.createDocumentFragment();

    list.slice(0, visibleLimit).forEach((s) => {
      const isM = mastered.has(s.id);
      const isS = starred.has(s.id);
      const isOrig = perCardOrig[s.id] ?? showOriginalsAll;
      const isPhoto = !isOrig && Boolean(s.hasGeneratedImage);
      const title = getCardTitle(s);
      const card = document.createElement("article");
      card.className = "slide-card" + (isM ? " mastered" : "");
      const modeBadge = isOrig
        ? "Original Slide"
        : (s.hasGeneratedImage ? "✨ Revised" : "SVG Card");
      const defText = s.definition || s.zh || "";
      const noteText = notes[s.id] ? `<div class="card-note">📝 ${escapeHtml(notes[s.id].slice(0, 36))}</div>` : "";
      const toggleBtnHtml = s.originalSlide
        ? `<button type="button" class="card-action-btn" data-toggle-orig="1">${isOrig ? "✨ View Revised" : "📄 Original"}</button>`
        : "";
      const imgExt = getImgExt(s.standaloneImage);
      const downloadBtnHtml = s.hasGeneratedImage && s.standaloneImage
        ? `<a href="${escapeHtml(s.standaloneImage)}" download="${escapeHtml(s.id)}.${imgExt}" class="card-action-btn primary" data-download-png="1">⬇ ${imgExt.toUpperCase()}</a>`
        : "";

      card.innerHTML = `
        <div class="slide-thumb">
          <img src="${escapeHtml(getSlideImg(s, isOrig))}" alt="${escapeHtml(title)}" class="${isPhoto ? "is-photo" : ""}" loading="lazy" />
          <span class="num-badge">#${String(s.num).padStart(4, "0")}</span>
          <div class="status-badges">
            <span class="revised-pill">${modeBadge}</span>
            ${isS ? `<span class="star-badge">★</span>` : ""}
            ${isM ? `<span class="master-badge">✓</span>` : ""}
          </div>
        </div>
        <div class="card-body">
          <div class="card-phrase-row">
            <span class="card-phrase">${escapeHtml(title)}</span>
          </div>
          ${defText ? `<div class="card-def">${escapeHtml(defText)}</div>` : ""}
          ${noteText}
          ${(toggleBtnHtml || downloadBtnHtml) ? `<div class="card-inline-actions">${toggleBtnHtml}${downloadBtnHtml}</div>` : ""}
        </div>
      `;
      const toggleBtn = card.querySelector("[data-toggle-orig]");
      if (toggleBtn) {
        toggleBtn.addEventListener("click", (e) => {
          e.stopPropagation();
          perCardOrig[s.id] = !(perCardOrig[s.id] ?? showOriginalsAll);
          renderGallery();
        });
      }
      const dlLink = card.querySelector("[data-download-png]");
      if (dlLink) {
        dlLink.addEventListener("click", (e) => e.stopPropagation());
      }
      card.addEventListener("click", () => openModal(s));
      frag.appendChild(card);
    });

    slidesGrid.appendChild(frag);
    loadMoreBtn.classList.toggle("hidden", visibleLimit >= list.length);
  }

  function openModal(s, showOrig = (perCardOrig[s.id] ?? showOriginalsAll)) {
    const isM = mastered.has(s.id);
    const isS = starred.has(s.id);
    const title = getCardTitle(s);
    const modeLabel = showOrig
      ? " · 📄 Original Slide"
      : (s.hasGeneratedImage ? " · ✨ Revised Illustration" : " · SVG Card");
    const modalExt = getImgExt(s.standaloneImage);
    const downloadHtml = s.hasGeneratedImage && s.standaloneImage
      ? `<a href="${escapeHtml(s.standaloneImage)}" download="${escapeHtml(s.id)}.${modalExt}" class="btn-chip" style="text-decoration:none;">⬇ Download ${modalExt.toUpperCase()}</a>`
      : "";
    const captionHtml = !showOrig && s.hasGeneratedImage ? buildCaptionHtml(s) : "";

    modalContent.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.8rem;padding-right:2.5rem;flex-wrap:wrap;gap:0.5rem;">
        <h2 style="font-family:'Fraunces',serif;color:var(--green-dark);">#${s.num} ${escapeHtml(title)}${modeLabel}</h2>
        <div style="display:flex;gap:0.5rem;flex-wrap:wrap;">
          ${s.originalSlide ? `<button class="btn-chip" id="mToggleStyleBtn">${showOrig ? "✨ View Revised" : "📄 View Original"}</button>` : ""}
          ${downloadHtml}
          <button class="btn-chip" id="mStarBtn">${isS ? "★ Starred" : "☆ Star"}</button>
          <button class="btn btn-success ${isM ? "is-mastered" : ""}" id="mMasterBtn">${isM ? "✓ Mastered" : "✓ Mark Mastered"}</button>
        </div>
      </div>
      <div class="modal-img-wrap">
        <img src="${escapeHtml(getSlideImg(s, showOrig))}" alt="${escapeHtml(title)}" />
      </div>
      ${captionHtml}
      <div style="display:flex;gap:0.75rem;align-items:center;flex-wrap:wrap;">
        <input type="text" id="mNoteInput" value="${(notes[s.id] || "").replace(/"/g, "&quot;")}" placeholder="📝 Add keyword or personal memory note..." style="flex:1;padding:0.65rem 0.9rem;border:1px solid var(--border);border-radius:10px;font-family:inherit;" />
        <button class="btn btn-outline" id="mPrevBtn">← Prev</button>
        <button class="btn btn-outline" id="mNextBtn">Next →</button>
      </div>
    `;

    const toggleStyleBtn = document.getElementById("mToggleStyleBtn");
    if (toggleStyleBtn) {
      toggleStyleBtn.addEventListener("click", () => openModal(s, !showOrig));
    }

    document.getElementById("mStarBtn").addEventListener("click", (e) => {
      if (starred.has(s.id)) starred.delete(s.id);
      else starred.add(s.id);
      saveState();
      e.target.textContent = starred.has(s.id) ? "★ Starred" : "☆ Star";
      renderGallery();
    });

    document.getElementById("mMasterBtn").addEventListener("click", (e) => {
      if (mastered.has(s.id)) mastered.delete(s.id);
      else mastered.add(s.id);
      saveState();
      const nowM = mastered.has(s.id);
      e.target.textContent = nowM ? "✓ Mastered" : "✓ Mark Mastered";
      e.target.classList.toggle("is-mastered", nowM);
      renderGallery();
    });

    document.getElementById("mNoteInput").addEventListener("input", (e) => {
      notes[s.id] = e.target.value;
      saveState();
      renderGallery();
    });

    document.getElementById("mPrevBtn").addEventListener("click", () => {
      const prev = SLIDES[(s.num - 2 + SLIDES.length) % SLIDES.length];
      openModal(prev);
    });
    document.getElementById("mNextBtn").addEventListener("click", () => {
      const next = SLIDES[s.num % SLIDES.length];
      openModal(next);
    });

    slideModal.classList.remove("hidden");
  }

  // Study Deck
  function rebuildStudy() {
    studyList = studyUnmasteredOnly ? SLIDES.filter((s) => !mastered.has(s.id)) : [...SLIDES];
    if (!studyList.length) studyList = [...SLIDES];
    studyIdx = 0;
    renderStudy();
  }

  function renderStudy() {
    const s = studyList[studyIdx];
    if (!s) return;
    document.getElementById("studyCounter").textContent = `Card ${studyIdx + 1} / ${studyList.length} (#${s.num} · ${getCardTitle(s)})`;
    document.getElementById("studyImg").src = getSlideImg(s, studyShowOrig);
    const toggleOrigBtn = document.getElementById("studyToggleOrigBtn");
    if (toggleOrigBtn) {
      toggleOrigBtn.classList.toggle("hidden", !s.originalSlide);
      toggleOrigBtn.textContent = studyShowOrig ? "✨ View Revised" : "📄 Original Slide";
      toggleOrigBtn.dataset.active = String(studyShowOrig);
    }
    const studyCaption = document.getElementById("studyCaption");
    if (studyCaption) {
      if (!studyShowOrig && s.hasGeneratedImage) {
        studyCaption.innerHTML = buildCaptionHtml(s).replace(/^[\s\S]*?<div class="flashcard-caption">/, "").replace(/<\/div>\s*$/, "");
        studyCaption.classList.remove("hidden");
      } else {
        studyCaption.innerHTML = "";
        studyCaption.classList.add("hidden");
      }
    }
    document.getElementById("studyNoteInput").value = notes[s.id] || "";
    document.getElementById("studyStarBtn").textContent = starred.has(s.id) ? "★ Starred" : "☆ Star";
    const mBtn = document.getElementById("studyMasterBtn");
    const isM = mastered.has(s.id);
    mBtn.textContent = isM ? "✓ Mastered" : "✓ Mark Mastered";
    mBtn.classList.toggle("is-mastered", isM);
  }

  // Daily 10 Sprint
  function startSprint() {
    const pool = SLIDES.filter((s) => !mastered.has(s.id));
    const src = pool.length >= 10 ? pool : SLIDES;
    sprintQueue = [...src].sort(() => Math.random() - 0.5).slice(0, 10);
    sprintDone = 0;
    renderSprint();
  }

  function renderSprint() {
    const fill = document.getElementById("sprintFill");
    const stage = document.getElementById("sprintStage");
    fill.style.width = `${(sprintDone / 10) * 100}%`;

    if (!sprintQueue.length) {
      stage.innerHTML = `
        <div class="study-card-wrap" style="text-align:center;padding:3rem 1.5rem;">
          <div style="font-size:3rem;margin-bottom:0.5rem;">🎉</div>
          <h2 style="font-family:'Fraunces',serif;color:var(--green-dark);margin-bottom:0.5rem;">Daily 10 Sprint Complete!</h2>
          <p class="muted" style="margin-bottom:1.25rem;">Awesome job! You reviewed 10 phrasal word mind-maps.</p>
          <button class="btn btn-primary" id="sprintAgainBtn">Start Another 10-Card Sprint</button>
        </div>
      `;
      document.getElementById("sprintAgainBtn").addEventListener("click", startSprint);
      return;
    }

    const s = sprintQueue[0];
    const sprintCaption = s.hasGeneratedImage ? buildCaptionHtml(s) : "";
    stage.innerHTML = `
      <div class="study-card-wrap">
        <div class="study-meta-bar">
          <span class="study-counter">Sprint Progress: ${sprintDone} / 10 Mastered · #${s.num} ${escapeHtml(getCardTitle(s))}</span>
        </div>
        <div class="study-img-frame"><img src="${escapeHtml(getSlideImg(s))}" alt="Mind-Map #${s.num}" /></div>
        ${sprintCaption}
        <div style="display:flex;justify-content:center;gap:1rem;margin-top:1.1rem;flex-wrap:wrap;">
          <button class="btn btn-outline" id="spAgainBtn">🔁 Review Again Later</button>
          <button class="btn btn-success" id="spGotItBtn">✓ Got It! (Mark Mastered)</button>
        </div>
      </div>
    `;

    document.getElementById("spAgainBtn").addEventListener("click", () => {
      sprintQueue.push(sprintQueue.shift());
      renderSprint();
    });
    document.getElementById("spGotItBtn").addEventListener("click", () => {
      mastered.add(s.id);
      saveState();
      sprintQueue.shift();
      sprintDone += 1;
      renderSprint();
      renderGallery();
    });
  }

  function switchMode(mode) {
    currentMode = mode;
    document.querySelectorAll(".mode-tab").forEach((t) => t.classList.toggle("active", t.dataset.mode === mode));
    document.querySelectorAll(".view").forEach((v) => v.classList.toggle("active", v.id === `view-${mode}`));
    document.getElementById("heroSection").classList.toggle("hidden", mode !== "gallery");
    if (mode === "study") renderStudy();
    if (mode === "sprint" && !sprintQueue.length && sprintDone === 0) startSprint();
  }

  document.querySelectorAll(".mode-tab").forEach((t) => t.addEventListener("click", () => switchMode(t.dataset.mode)));
  document.getElementById("heroStudyBtn").addEventListener("click", () => switchMode("study"));
  document.getElementById("heroSprintBtn").addEventListener("click", () => switchMode("sprint"));

  document.querySelectorAll(".cat-pill").forEach((p) => {
    p.addEventListener("click", () => {
      document.querySelectorAll(".cat-pill").forEach((x) => x.classList.remove("active"));
      p.classList.add("active");
      activeRange = p.dataset.range;
      visibleLimit = 48;
      renderGallery();
    });
  });

  const revisedCount = SLIDES.filter((s) => s.hasGeneratedImage).length;
  const onlyRevisedBtn = document.getElementById("onlyRevisedBtn");
  if (onlyRevisedBtn) {
    onlyRevisedBtn.textContent = `🎨 Illustrated Only (${revisedCount})`;
    onlyRevisedBtn.addEventListener("click", (e) => {
      onlyRevised = !onlyRevised;
      e.target.dataset.active = String(onlyRevised);
      visibleLimit = 48;
      renderGallery();
    });
  }
  const toggleOriginalsBtn = document.getElementById("toggleOriginalsBtn");
  if (toggleOriginalsBtn) {
    toggleOriginalsBtn.addEventListener("click", (e) => {
      showOriginalsAll = !showOriginalsAll;
      perCardOrig = {};
      e.target.dataset.active = String(showOriginalsAll);
      e.target.textContent = showOriginalsAll ? "✨ Show Revised" : "👁️ Show Originals";
      renderGallery();
    });
  }

  searchInput.addEventListener("input", () => { visibleLimit = 48; renderGallery(); });
  document.getElementById("onlyStarredBtn").addEventListener("click", (e) => {
    onlyStarred = !onlyStarred;
    e.target.dataset.active = String(onlyStarred);
    renderGallery();
  });
  document.getElementById("onlyUnmasteredBtn").addEventListener("click", (e) => {
    onlyUnmastered = !onlyUnmastered;
    e.target.dataset.active = String(onlyUnmastered);
    renderGallery();
  });
  loadMoreBtn.addEventListener("click", () => { visibleLimit += 48; renderGallery(); });

  const studyToggleOrigBtn = document.getElementById("studyToggleOrigBtn");
  if (studyToggleOrigBtn) {
    studyToggleOrigBtn.addEventListener("click", () => {
      studyShowOrig = !studyShowOrig;
      renderStudy();
    });
  }
  document.getElementById("studyPrevBtn").addEventListener("click", () => { studyIdx = (studyIdx - 1 + studyList.length) % studyList.length; studyShowOrig = false; renderStudy(); });
  document.getElementById("studyNextBtn").addEventListener("click", () => { studyIdx = (studyIdx + 1) % studyList.length; studyShowOrig = false; renderStudy(); });
  document.getElementById("studyShuffleBtn").addEventListener("click", () => { studyList.sort(() => Math.random() - 0.5); studyIdx = 0; studyShowOrig = false; renderStudy(); });
  document.getElementById("studyUnmasteredBtn").addEventListener("click", (e) => {
    studyUnmasteredOnly = !studyUnmasteredOnly;
    e.target.dataset.active = String(studyUnmasteredOnly);
    rebuildStudy();
  });
  document.getElementById("studyStarBtn").addEventListener("click", () => {
    const s = studyList[studyIdx];
    if (starred.has(s.id)) starred.delete(s.id); else starred.add(s.id);
    saveState(); renderStudy(); renderGallery();
  });
  document.getElementById("studyMasterBtn").addEventListener("click", () => {
    const s = studyList[studyIdx];
    if (mastered.has(s.id)) mastered.delete(s.id); else mastered.add(s.id);
    saveState(); renderStudy(); renderGallery();
  });
  document.getElementById("studyNoteInput").addEventListener("input", (e) => {
    const s = studyList[studyIdx];
    notes[s.id] = e.target.value;
    saveState(); renderGallery();
  });
  document.getElementById("newSprintBtn").addEventListener("click", startSprint);

  document.getElementById("modalCloseBtn").addEventListener("click", () => slideModal.classList.add("hidden"));
  slideModal.addEventListener("click", (e) => { if (e.target === slideModal) slideModal.classList.add("hidden"); });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") slideModal.classList.add("hidden");
    if (currentMode === "study" && document.activeElement.tagName !== "INPUT") {
      if (e.key === "ArrowRight") { studyIdx = (studyIdx + 1) % studyList.length; studyShowOrig = false; renderStudy(); }
      else if (e.key === "ArrowLeft") { studyIdx = (studyIdx - 1 + studyList.length) % studyList.length; studyShowOrig = false; renderStudy(); }
      else if (e.key.toLowerCase() === "m") { document.getElementById("studyMasterBtn").click(); }
      else if (e.key.toLowerCase() === "s") { document.getElementById("studyStarBtn").click(); }
    }
  });

  saveState();
  renderGallery();
})();
