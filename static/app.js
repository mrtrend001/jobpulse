const SAMPLE_RESUME = `Alex Chen
B.S. Computer Science, junior
alex.chen@example.edu | github.com/alexchen

Education
University of Washington, Computer Science, expected 2027
Coursework: algorithms, data structures, distributed systems, machine learning

Skills
Python, FastAPI, SQL, PostgreSQL, JavaScript, React, Git, Docker, Linux, REST, Pandas

Projects
Job board API — Built a FastAPI service with PostgreSQL, Docker, and GitHub Actions CI.
Campus marketplace — React frontend with a Node.js REST API.
ML classifier — Trained a scikit-learn model in Python with Pandas and NumPy.

Experience
Software engineering intern, campus IT — Wrote Python scripts, used Linux and Git, documented REST APIs.
`;

const state = {
  jobs: [],
  selectedId: null,
};

const $ = (id) => document.getElementById(id);

function showToast(message) {
  const toast = $("toast");
  toast.textContent = message;
  toast.classList.remove("hidden");
  window.setTimeout(() => toast.classList.add("hidden"), 3200);
}

function setView(name) {
  document.querySelectorAll(".tab").forEach((tab) => {
    tab.classList.toggle("active", tab.dataset.view === name);
  });
  document.querySelectorAll(".view").forEach((view) => {
    view.classList.toggle("active", view.id === `view-${name}`);
  });
  if (name === "evals") loadEvals();
}

function roleLabel(role) {
  return (
    {
      backend: "Backend",
      fullstack: "Full stack",
      ai_ml: "AI / ML",
      data: "Data",
      security: "Security",
      other: "Other",
    }[role] || "Unclassified"
  );
}

function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text != null) node.textContent = text;
  return node;
}

async function api(path, options) {
  const response = await fetch(path, options);
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = data.detail || `Request failed (${response.status})`;
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return data;
}

function renderJobs(jobs) {
  const grid = $("jobGrid");
  grid.replaceChildren();
  if (!jobs.length) {
    const empty = el("div", "empty-state");
    empty.append(el("p", "empty-title", "No internships match these filters."));
    empty.append(
      el("p", "muted", "Try a broader search, or clear the company, role, and skill filters.")
    );
    grid.append(empty);
    return;
  }
  for (const job of jobs) {
    const card = el("article", "job-card");
    card.append(el("p", "eyebrow", job.company));
    card.append(el("h3", "", job.title));
    card.append(el("p", "muted", job.location || "Location not listed"));
    const badges = el("div", "badges");
    badges.append(el("span", "badge role", roleLabel(job.role_type)));
    if (job.mentions_sponsorship) badges.append(el("span", "badge", "Sponsorship"));
    card.append(badges);
    const tags = el("div", "tags");
    (job.skills || []).slice(0, 6).forEach((skill) => tags.append(el("span", "tag", skill)));
    card.append(tags);
    const footer = el("footer");
    footer.append(el("span", "muted", job.analysis_engine === "openai" ? "OpenAI" : "Local engine"));
    const button = el("button", "ghost", "Analyze / Details");
    button.type = "button";
    button.addEventListener("click", () => openDrawer(job.id));
    footer.append(button);
    card.append(footer);
    grid.append(card);
  }
}

function fillCompanies(jobs) {
  const select = $("companyFilter");
  const current = select.value;
  const companies = [...new Set(jobs.map((job) => job.company))].sort();
  select.replaceChildren(new Option("All companies", ""));
  companies.forEach((company) => select.append(new Option(company, company)));
  select.value = current;
}

async function loadJobs() {
  const grid = $("jobGrid");
  if (!grid.children.length || grid.querySelector(".loading-state")) {
    grid.setAttribute("aria-busy", "true");
  }
  const params = new URLSearchParams();
  const search = $("searchInput").value.trim();
  const company = $("companyFilter").value;
  const role = $("roleFilter").value;
  const skill = $("skillFilter").value.trim();
  if (search) params.set("search", search);
  if (company) params.set("company", company);
  if (role) params.set("role_type", role);
  if (skill) params.set("skill", skill);
  if ($("sponsorFilter").checked) params.set("sponsorship_only", "true");
  params.set("limit", "100");
  const data = await api(`/api/jobs?${params.toString()}`);
  state.jobs = data.jobs;
  $("jobCount").textContent = `${data.total} internship${data.total === 1 ? "" : "s"}`;
  renderJobs(data.jobs);
  $("jobGrid").setAttribute("aria-busy", "false");
  if (!company && !search && !role && !skill && !$("sponsorFilter").checked) {
    fillCompanies(data.jobs);
  }
}

async function openDrawer(jobId) {
  const job = await api(`/api/jobs/${jobId}`);
  state.selectedId = job.id;
  $("drawerCompany").textContent = job.company;
  $("drawerTitle").textContent = job.title;
  $("drawerMeta").textContent = [job.location, job.source].filter(Boolean).join(" · ");
  const badges = $("drawerBadges");
  badges.replaceChildren();
  badges.append(el("span", "badge role", roleLabel(job.role_type)));
  if (job.mentions_sponsorship) badges.append(el("span", "badge", "Sponsorship mentioned"));
  $("drawerSummary").textContent = job.summary || "";
  const skills = $("drawerSkills");
  skills.replaceChildren();
  (job.skills || []).forEach((skill) => skills.append(el("span", "tag", skill)));
  $("drawerDescription").textContent = job.description;
  $("drawerEngine").textContent = job.analysis_engine
    ? `Last analysis engine: ${job.analysis_engine === "openai" ? "OpenAI" : "local"}`
    : "Not analyzed yet";
  const link = $("drawerLink");
  if (job.url) {
    link.href = job.url;
    link.classList.remove("hidden");
  } else {
    link.removeAttribute("href");
  }
  $("drawer").classList.remove("hidden");
}

function closeDrawer() {
  $("drawer").classList.add("hidden");
}

async function analyzeSelected() {
  if (!state.selectedId) return;
  $("analyzeBtn").disabled = true;
  try {
    const result = await api(`/api/jobs/${state.selectedId}/analyze`, { method: "POST" });
    $("drawerSummary").textContent = result.analysis.summary;
    const skills = $("drawerSkills");
    skills.replaceChildren();
    result.analysis.skills.forEach((skill) => skills.append(el("span", "tag", skill)));
    $("drawerEngine").textContent = `Analysis engine: ${result.engine === "openai" ? "OpenAI" : "local"}`;
    showToast(`Analyzed with the ${result.engine === "openai" ? "OpenAI" : "local"} engine`);
    await loadJobs();
  } catch (error) {
    showToast(error.message);
  } finally {
    $("analyzeBtn").disabled = false;
  }
}

async function syncJobs() {
  const button = $("syncBtn");
  button.disabled = true;
  $("syncStatus").textContent = "Syncing public boards…";
  try {
    const result = await api("/api/sync", { method: "POST" });
    const message = `Fetched ${result.fetched}, inserted ${result.inserted}, skipped ${result.skipped_duplicates} duplicates.`;
    $("syncStatus").textContent = message;
    showToast(message);
    $("companyFilter").value = "";
    await loadJobs();
  } catch (error) {
    $("syncStatus").textContent = error.message;
    showToast(error.message);
  } finally {
    button.disabled = false;
  }
}

function renderMatches(payload) {
  $("matchEngine").textContent = `Engine: ${payload.engine === "openai" ? "OpenAI" : "local"} · Resume skills: ${
    payload.resume_skills.join(", ") || "none extracted"
  }`;
  const root = $("matchResults");
  root.replaceChildren();
  payload.matches.forEach((item) => {
    const card = el("article", "match-card");
    const row = el("div", "score-row");
    row.append(el("span", "", `${item.job.company} · ${item.job.title}`));
    row.append(el("span", "", `${item.score}`));
    card.append(row);
    const bar = el("div", "bar");
    const fill = el("span");
    fill.style.width = `${item.score}%`;
    bar.append(fill);
    card.append(bar);
    const tags = el("div", "tags");
    item.matched_skills.forEach((skill) => tags.append(el("span", "tag match", skill)));
    item.missing_skills.forEach((skill) => tags.append(el("span", "tag miss", skill)));
    card.append(tags);
    card.append(el("p", "muted", item.explanation));
    root.append(card);
  });
}

async function runMatch() {
  const resume = $("resumeInput").value.trim();
  if (resume.length < 20) {
    showToast("Paste a longer resume before matching.");
    return;
  }
  $("matchBtn").disabled = true;
  try {
    const payload = await api("/api/match", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ resume_text: resume }),
    });
    renderMatches(payload);
  } catch (error) {
    showToast(error.message);
  } finally {
    $("matchBtn").disabled = false;
  }
}

async function loadEvals() {
  const root = $("evalCards");
  try {
    const data = await api("/api/evals");
    const cards = [
      ["Schema validity", `${data.schema_validity_pct.toFixed(1)}%`],
      ["Skill F1", data.skill_f1.toFixed(3)],
      ["Skill precision", data.skill_precision.toFixed(3)],
      ["Skill recall", data.skill_recall.toFixed(3)],
      ["Role accuracy", `${(data.role_accuracy * 100).toFixed(1)}%`],
      ["Latency p50", `${data.latency_p50_ms.toFixed(1)} ms`],
      ["Latency p95", `${data.latency_p95_ms.toFixed(1)} ms`],
      ["Dataset size", String(data.dataset_size)],
    ];
    root.replaceChildren();
    cards.forEach(([label, value]) => {
      const card = el("article", "eval-card");
      card.append(el("p", "muted", label));
      card.append(el("strong", "", value));
      root.append(card);
    });
  } catch (error) {
    root.replaceChildren(el("p", "muted", error.message));
  }
}

async function loadHealth() {
  try {
    const health = await api("/api/health");
    $("enginePill").textContent = health.openai_configured
      ? "Engine: OpenAI available"
      : "Engine: local";
  } catch {
    $("enginePill").textContent = "Engine: unavailable";
  }
}

document.querySelectorAll(".tab").forEach((tab) => {
  tab.addEventListener("click", () => setView(tab.dataset.view));
});
$("filters").addEventListener("submit", (event) => event.preventDefault());
["searchInput", "companyFilter", "roleFilter", "skillFilter", "sponsorFilter"].forEach((id) => {
  $(id).addEventListener("input", () => loadJobs().catch((error) => showToast(error.message)));
  $(id).addEventListener("change", () => loadJobs().catch((error) => showToast(error.message)));
});
$("syncBtn").addEventListener("click", syncJobs);
$("closeDrawer").addEventListener("click", closeDrawer);
$("drawer").addEventListener("click", (event) => {
  if (event.target.id === "drawer") closeDrawer();
});
$("analyzeBtn").addEventListener("click", analyzeSelected);
$("sampleResumeBtn").addEventListener("click", () => {
  $("resumeInput").value = SAMPLE_RESUME;
});
$("matchBtn").addEventListener("click", runMatch);

function isTypingTarget(target) {
  if (!target) return false;
  const tag = target.tagName;
  return tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || target.isContentEditable;
}

document.addEventListener("keydown", (event) => {
  if (event.key === "/" && !event.ctrlKey && !event.metaKey && !event.altKey && !isTypingTarget(event.target)) {
    event.preventDefault();
    setView("explore");
    $("searchInput").focus();
    return;
  }
  if (event.key !== "Escape") return;
  if (!$("drawer").classList.contains("hidden")) {
    closeDrawer();
  } else if (document.activeElement === $("searchInput") && $("searchInput").value) {
    $("searchInput").value = "";
    loadJobs().catch((error) => showToast(error.message));
  }
});

loadHealth();
loadJobs().catch((error) => {
  $("jobCount").textContent = error.message;
  const grid = $("jobGrid");
  grid.setAttribute("aria-busy", "false");
  grid.replaceChildren(el("p", "muted", "Could not load internships. Refresh the page to try again."));
});
