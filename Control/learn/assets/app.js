/* Controls Lab — shared navigation, progress and UI behavior */

const MODULES = [
  { id: "00", file: "00-setup.html", title: "Setup & Tooling", phase: "Foundations", hours: "~1 hr", blurb: "Get the site and the Python toolbox running. Tour the control library you will use all course." },
  { id: "01", file: "01-math-refresher.html", title: "Math Refresher", phase: "Foundations", hours: "~2.5 hrs", blurb: "Complex numbers, Laplace, ODEs and eigenvalues — the minimum toolkit for everything that follows." },
  { id: "02", file: "02-systems-and-signals.html", title: "Signals & Systems", phase: "Foundations", hours: "~2.5 hrs", blurb: "Step response, poles and zeros, damping, stability and a first look at frequency response." },
  { id: "03", file: "03-pid-fundamentals.html", title: "PID Fundamentals", phase: "PID", hours: "~2.5 hrs", blurb: "Where each term comes from, what it does, and the practical details: sample time, windup and noise." },
  { id: "04", file: "04-pid-lab.html", title: "PID Lab", phase: "PID", hours: "~2.5 hrs", blurb: "Tune a real plant to a spec sheet, then break it with saturation and noise and fix it properly." },
  { id: "05", file: "05-modeling-eom.html", title: "Modeling & EOM", phase: "Modeling", hours: "~3 hrs", blurb: "Turn physics into equations of motion, then into a state-space model. Satellite attitude is the running example." },
  { id: "06", file: "06-state-space.html", title: "State Space", phase: "Modeling", hours: "~2.5 hrs", blurb: "A, B, C, D, canonical forms, eigenvalues, controllability and observability." },
  { id: "07", file: "07-stability-frequency.html", title: "Stability & Frequency Response", phase: "Design", hours: "~2.5 hrs", blurb: "Root locus, Bode plots, gain and phase margins, sensitivity and disturbance rejection." },
  { id: "08", file: "08-controller-design.html", title: "Controller Design", phase: "Design", hours: "~3 hrs", blurb: "Pole placement, LQR and observer-based control — design directly on the state-space model." },
  { id: "09", file: "09-state-estimation.html", title: "State Estimation & Kalman", phase: "Estimation", hours: "~3.5 hrs", blurb: "Luenberger observers, the Kalman filter and EKF, framed around satellite attitude determination." },
  { id: "10", file: "10-satellite-capstone.html", title: "Satellite ADCS Capstone", phase: "Capstone", hours: "~10+ hrs", blurb: "Deploy, detumble, then track a non-cooperative object: integrate plant, modes, controller and estimator. This is the project you code yourself." },
  { id: "11", file: "11-next-steps.html", title: "Next Steps", phase: "Capstone", hours: "~1 hr", blurb: "Hardware-in-the-loop, flight software, advanced control and a curated reading list." },
];

const PHASES = ["Foundations", "PID", "Modeling", "Design", "Estimation", "Capstone"];
const STORE = "controls-progress-v1";
const THEME = "controls-theme";
const currentId = document.body.dataset.module || null;

/* ---------- storage ---------- */

function getProgress() {
  try {
    return JSON.parse(localStorage.getItem(STORE)) || {};
  } catch (err) {
    return {};
  }
}

function saveProgress(p) {
  try {
    localStorage.setItem(STORE, JSON.stringify(p));
  } catch (err) {
    /* ignore */
  }
}

function isDone(id) {
  return !!getProgress()[id];
}

function toggleDone(id) {
  const p = getProgress();
  if (p[id]) delete p[id];
  else p[id] = true;
  saveProgress(p);
  refreshProgress();
}

/* ---------- sidebar ---------- */

function buildSidebar() {
  const el = document.getElementById("sidebar");
  if (!el) return;

  const groups = PHASES.map((phase) => {
    const links = MODULES.filter((m) => m.phase === phase)
      .map(
        (m) => `
        <a class="nav-link${m.id === currentId ? " active" : ""}" href="${m.file}" data-id="${m.id}" data-search="${(m.title + " " + m.blurb).toLowerCase()}">
          <span class="nav-num">${m.id}</span>
          <span class="nav-title">${m.title}</span>
          <span class="nav-status" aria-hidden="true"></span>
        </a>`
      )
      .join("");
    return `<div class="nav-phase">${phase}</div>${links}`;
  }).join("");

  el.innerHTML = `
    <div class="sidebar-inner">
      <a class="brand brand-side" href="index.html">
        <span class="brand-mark" aria-hidden="true">&#9672;</span>
        <span class="brand-text">Controls Lab</span>
      </a>
      <div class="progress-wrap">
        <div class="progress-label"><span>Course progress</span><strong data-progress-pct>0%</strong></div>
        <div class="progress-track"><div class="progress-fill"></div></div>
      </div>
      <input id="nav-search" class="nav-search" type="search" placeholder="Filter modules&hellip;" aria-label="Filter modules">
      <nav class="nav" aria-label="Course modules">${groups}</nav>
      <div class="sidebar-foot">
        <button id="reset-progress" type="button">Reset progress</button>
      </div>
    </div>`;

  const search = document.getElementById("nav-search");
  search.addEventListener("input", () => {
    const q = search.value.trim().toLowerCase();
    document.querySelectorAll(".nav-link").forEach((a) => {
      const match = !q || (a.dataset.search || "").includes(q);
      a.style.display = match ? "" : "none";
    });
    document.querySelectorAll(".nav-phase").forEach((heading) => {
      let node = heading.nextElementSibling;
      let any = false;
      while (node && !node.classList.contains("nav-phase")) {
        if (node.classList.contains("nav-link") && node.style.display !== "none") any = true;
        node = node.nextElementSibling;
      }
      heading.style.display = any ? "" : "none";
    });
    document.querySelectorAll(".roadmap-card").forEach((card) => {
      const match = !q || card.textContent.toLowerCase().includes(q);
      card.style.display = match ? "" : "none";
    });
    document.querySelectorAll(".phase-block").forEach((block) => {
      const visible = Array.from(block.querySelectorAll(".roadmap-card")).some((c) => c.style.display !== "none");
      block.style.display = visible ? "" : "none";
    });
  });

  document.getElementById("reset-progress").addEventListener("click", () => {
    if (confirm("Reset all module completion state?")) {
      saveProgress({});
      refreshProgress();
    }
  });
}

/* ---------- topbar ---------- */

function buildTopbar() {
  const el = document.getElementById("topbar");
  if (!el) return;

  el.innerHTML = `
    <button class="menu-btn" id="menuBtn" type="button" aria-label="Toggle navigation">&#9776;</button>
    <a class="brand" href="index.html">
      <span class="brand-mark" aria-hidden="true">&#9672;</span>
      <span class="brand-text">Controls Lab</span>
    </a>
    <div class="topbar-spacer"></div>
    <div class="topbar-progress">
      <div class="mini-track"><div class="mini-fill"></div></div>
      <span data-progress-pct>0%</span>
    </div>
    <button class="btn" id="themeBtn" type="button">Dark mode</button>
    <button class="btn btn-primary" id="completeBtn" type="button">Mark complete</button>`;

  const menu = document.getElementById("menuBtn");
  const overlay = document.getElementById("overlay");
  menu.addEventListener("click", () => document.body.classList.toggle("nav-open"));
  if (overlay) overlay.addEventListener("click", () => document.body.classList.remove("nav-open"));

  document.getElementById("themeBtn").addEventListener("click", () => {
    const next = document.documentElement.dataset.theme === "dark" ? "light" : "dark";
    applyTheme(next);
  });

  const complete = document.getElementById("completeBtn");
  complete.addEventListener("click", () => {
    if (currentId) toggleDone(currentId);
  });

  if (!currentId) complete.style.display = "none";
}

/* ---------- footer pager ---------- */

function buildFooter() {
  const el = document.getElementById("page-footer");
  if (!el) return;

  if (!currentId) {
    el.innerHTML = `
      <div class="pager">
        <span class="empty"></span>
        <a class="next" href="00-setup.html">
          <span class="pager-label">Start here</span>
          <span class="pager-title">00 &middot; Setup &amp; Tooling &rarr;</span>
        </a>
      </div>`;
    return;
  }

  const idx = MODULES.findIndex((m) => m.id === currentId);
  const prev = idx > 0 ? MODULES[idx - 1] : null;
  const next = idx >= 0 && idx < MODULES.length - 1 ? MODULES[idx + 1] : null;

  el.innerHTML = `
    <div class="pager">
      ${prev ? `<a class="prev" href="${prev.file}"><span class="pager-label">&larr; Previous</span><span class="pager-title">${prev.id} &middot; ${prev.title}</span></a>` : `<span class="empty"></span>`}
      ${next ? `<a class="next" href="${next.file}"><span class="pager-label">Next &rarr;</span><span class="pager-title">${next.id} &middot; ${next.title}</span></a>` : `<a class="next" href="index.html"><span class="pager-label">Finished</span><span class="pager-title">Back to the roadmap</span></a>`}
    </div>`;
}

/* ---------- roadmap (index only) ---------- */

function renderRoadmap() {
  const el = document.getElementById("roadmap");
  if (!el) return;

  el.innerHTML = PHASES.map((phase) => {
    const cards = MODULES.filter((m) => m.phase === phase)
      .map(
        (m) => `
        <a class="roadmap-card" href="${m.file}" data-id="${m.id}">
          <div class="card-top">
            <span class="card-num">${m.id}</span>
            <span class="card-status">Not started</span>
          </div>
          <h3>${m.title}</h3>
          <p>${m.blurb}</p>
          <div class="card-meta">${phase} &middot; ${m.hours}</div>
        </a>`
      )
      .join("");
    return `<section class="phase-block"><h2>${phase}</h2><div class="roadmap">${cards}</div></section>`;
  }).join("");
}

/* ---------- progress refresh ---------- */

function refreshProgress() {
  const p = getProgress();
  const done = MODULES.filter((m) => p[m.id]).length;
  const pct = Math.round((done / MODULES.length) * 100);

  document.querySelectorAll(".progress-fill, .mini-fill").forEach((el) => {
    el.style.width = pct + "%";
  });
  document.querySelectorAll("[data-progress-pct]").forEach((el) => {
    el.textContent = pct + "%";
  });
  document.querySelectorAll("[data-progress-count]").forEach((el) => {
    el.textContent = `${done} of ${MODULES.length} modules complete`;
  });

  document.querySelectorAll(".nav-link").forEach((a) => {
    const doneNow = !!p[a.dataset.id];
    a.classList.toggle("done", doneNow);
    const status = a.querySelector(".nav-status");
    if (status) status.textContent = doneNow ? "\u2713" : "";
  });

  document.querySelectorAll(".roadmap-card").forEach((card) => {
    const doneNow = !!p[card.dataset.id];
    card.classList.toggle("is-done", doneNow);
    const status = card.querySelector(".card-status");
    if (status) status.textContent = doneNow ? "\u2713 Complete" : "Not started";
  });

  const btn = document.getElementById("completeBtn");
  if (btn && currentId) {
    const doneNow = !!p[currentId];
    btn.textContent = doneNow ? "\u2713 Completed" : "Mark complete";
    btn.classList.toggle("is-done", doneNow);
  }
}

/* ---------- theme ---------- */

function applyTheme(theme) {
  document.documentElement.dataset.theme = theme;
  try {
    localStorage.setItem(THEME, theme);
  } catch (err) {
    /* ignore */
  }
  const btn = document.getElementById("themeBtn");
  if (btn) btn.textContent = theme === "dark" ? "Light mode" : "Dark mode";
}

function initTheme() {
  let saved = null;
  try {
    saved = localStorage.getItem(THEME);
  } catch (err) {
    /* ignore */
  }
  const prefersDark = window.matchMedia && window.matchMedia("(prefers-color-scheme: dark)").matches;
  applyTheme(saved || (prefersDark ? "dark" : "light"));
}

/* ---------- code copy ---------- */

function setupCopyButtons() {
  document.querySelectorAll("pre").forEach((pre) => {
    if (pre.querySelector(".copy-btn")) return;
    const btn = document.createElement("button");
    btn.className = "copy-btn";
    btn.type = "button";
    btn.textContent = "Copy";
    btn.addEventListener("click", async () => {
      const code = pre.querySelector("code");
      const text = code ? code.innerText : pre.innerText;
      try {
        await navigator.clipboard.writeText(text);
        btn.textContent = "Copied";
      } catch (err) {
        btn.textContent = "Select";
      }
      setTimeout(() => {
        btn.textContent = "Copy";
      }, 1400);
    });
    pre.appendChild(btn);
  });
}

/* ---------- math ---------- */

function renderMath() {
  if (typeof renderMathInElement !== "function") return;
  renderMathInElement(document.body, {
    delimiters: [
      { left: "$$", right: "$$", display: true },
      { left: "\\[", right: "\\]", display: true },
      { left: "\\(", right: "\\)", display: false },
    ],
    throwOnError: false,
  });
}

/* ---------- init ---------- */

document.addEventListener("DOMContentLoaded", () => {
  buildTopbar();
  buildSidebar();
  buildFooter();
  renderRoadmap();
  setupCopyButtons();
  initTheme();
  refreshProgress();
  renderMath();
});
