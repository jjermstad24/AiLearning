/* Guidance Lab — shared navigation, progress and UI behavior */

const MODULES = [
  { id: "00", file: "00-setup.html", title: "Setup & Tooling", phase: "Foundations", hours: "~1 hr", blurb: "Get the site and the Python toolbox running. Tour the simulation stack you will use all course." },
  { id: "01", file: "01-frames-relative-motion.html", title: "Frames & Relative Motion", phase: "Foundations", hours: "~2 hrs", blurb: "Inertial, body and target frames, line-of-sight, range and closing velocity — the geometry of every guidance problem." },
  { id: "02", file: "02-pursuit-los.html", title: "Pursuit, LOS & Lead", phase: "Foundations", hours: "~2.5 hrs", blurb: "Pure pursuit, deviated pursuit and lead collision. See why chasing the target is usually a bad idea." },
  { id: "03", file: "03-proportional-navigation.html", title: "Proportional Navigation", phase: "Guidance Laws", hours: "~3 hrs", blurb: "The workhorse law: drive line-of-sight rate to zero. Derive it, then simulate a PN intercept for several navigation constants." },
  { id: "04", file: "04-augmented-pn.html", title: "Augmented PN & Variants", phase: "Guidance Laws", hours: "~2.5 hrs", blurb: "Compensate for target acceleration, gravity and autopilot lag. Compare PN, APN, PPN and true PN." },
  { id: "05", file: "05-trajectory-shaping.html", title: "Trajectory Shaping & Waypoints", phase: "Guidance Laws", hours: "~3 hrs", blurb: "Cross-track error, waypoint following, heading and altitude shaping for the midcourse phase." },
  { id: "06", file: "06-optimal-guidance.html", title: "Optimal & Predictive Guidance", phase: "Targeting", hours: "~3.5 hrs", blurb: "Zero-effort-miss and zero-effort-velocity, the Apollo guidance law, and how optimal control shows up in flight software." },
  { id: "07", file: "07-intercept-lambert.html", title: "Intercept & Lambert", phase: "Targeting", hours: "~3 hrs", blurb: "Time-to-go, the Lambert problem and how to aim at where the target will be, not where it is." },
  { id: "08", file: "08-terminal-homing.html", title: "Terminal Homing", phase: "Terminal", hours: "~3 hrs", blurb: "Seekers, field of view, measurement noise and lag. What happens to a clean law at short range." },
  { id: "09", file: "09-tuning-robustness.html", title: "Tuning, Robustness & Monte Carlo", phase: "Terminal", hours: "~3 hrs", blurb: "Dispersion, saturation, sensor noise and miss-distance statistics. Tune for the fleet, not one lucky run." },
  { id: "10", file: "10-rocket-capstone.html", title: "Guided Rocket Capstone", phase: "Capstone", hours: "~10+ hrs", blurb: "Boost, midcourse, terminal: integrate frames, guidance laws, autopilot and a moving target into one simulation you build." },
  { id: "11", file: "11-next-steps.html", title: "Next Steps", phase: "Capstone", hours: "~1 hr", blurb: "Hardware-in-the-loop, 6-DOF, verification and a curated reading list." },
];

const PHASES = ["Foundations", "Guidance Laws", "Targeting", "Terminal", "Capstone"];
const STORE = "guidance-progress-v1";
const THEME = "guidance-theme";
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
        <span class="brand-text">Guidance Lab</span>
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
      <span class="brand-text">Guidance Lab</span>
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
