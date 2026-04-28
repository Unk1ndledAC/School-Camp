/**
 * SchoolCamp - frontend logic (English only, no emoji, no CJK literals)
 */

// ---------------------------------------------------------------------------
// Application state
// ---------------------------------------------------------------------------
const state = {
  page:     1,
  perPage:  20,
  total:    0,
  pages:    0,
  keyword:  "",
  type:     "all",
  school:   "",
  is985:    "",
  is211:    "",
  dateFrom: "",
  dateTo:   "",
  sortBy:   "publish_date",
  order:    "desc",
  scrapeRunning: false,
  scrapeScope:   "all",
};

// ---------------------------------------------------------------------------
// DOM references
// ---------------------------------------------------------------------------
const $list      = document.getElementById("noticeList");
const $total     = document.getElementById("totalCount");
const $lastUpd   = document.getElementById("lastUpdate");
const $pages     = document.getElementById("pagination");
const $dot       = document.getElementById("scrapeIndicator");
const $dotText   = document.getElementById("scrapeText");
const $toast     = document.getElementById("toast");

// ---------------------------------------------------------------------------
// Utilities
// ---------------------------------------------------------------------------
function showToast(msg, ms = 2500) {
  $toast.textContent = msg;
  $toast.classList.add("show");
  setTimeout(() => $toast.classList.remove("show"), ms);
}

function esc(html) {
  return String(html)
    .replace(/&/g, "&amp;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;")
    .replace(/"/g, "&quot;");
}

function highlight(text, kw) {
  if (!kw || !text) return esc(text || "");
  const safe = kw.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  return esc(text).replace(
    new RegExp(safe, "gi"),
    m => `<span class="highlight">${m}</span>`
  );
}

function badgeClass(type) {
  return { summer: "badge-summer", winter: "badge-winter", exempt: "badge-exempt", baoyan: "badge-exempt" }[type] || "badge-other";
}

function fmtDate(s) {
  return s ? s.slice(0, 10) : "--";
}

// ---------------------------------------------------------------------------
// Load schools into dropdown
// ---------------------------------------------------------------------------
async function loadSchools() {
  try {
    const data = await fetch("/api/schools").then(r => r.json());
    const sel  = document.getElementById("selectSchool");
    data
      .sort((a, b) => (b.is_985 - a.is_985) || a.name.localeCompare(b.name))
      .forEach(s => {
        const opt = document.createElement("option");
        opt.value       = s.code;
        opt.textContent = s.name + (s.is_985 ? " [985]" : s.is_211 ? " [211]" : "");
        sel.appendChild(opt);
      });
  } catch (e) {
    console.warn("Could not load school list:", e);
  }
}

// ---------------------------------------------------------------------------
// Load and render notices
// ---------------------------------------------------------------------------
async function loadNotices() {
  $list.innerHTML = `<div class="loading-placeholder"><div class="spinner"></div><p>Loading...</p></div>`;

  const params = new URLSearchParams({
    page:      state.page,
    per_page:  state.perPage,
    keyword:   state.keyword,
    type:      state.type,
    school:    state.school,
    is985:     state.is985,
    is211:     state.is211,
    date_from: state.dateFrom,
    date_to:   state.dateTo,
    sort_by:   state.sortBy,
    order:     state.order,
  });

  try {
    const data = await fetch(`/api/notices?${params}`).then(r => r.json());
    state.total = data.total;
    state.pages = data.pages;
    $total.textContent = data.total;
    renderCards(data.data);
    renderPagination(data.page, data.pages);
  } catch (e) {
    $list.innerHTML = `<div class="empty-state"><p>Failed to load - is the server running?</p></div>`;
  }
}

// ---------------------------------------------------------------------------
// Render notice cards
// ---------------------------------------------------------------------------
function renderCards(notices) {
  if (!notices.length) {
    $list.innerHTML = `
      <div class="empty-state">
        <p>No notices found for the current filters.</p>
        <p style="font-size:13px;margin-top:8px">
          Try adjusting your filters or click <strong>Refresh Data</strong> to fetch new notices.
        </p>
      </div>`;
    return;
  }

  const kw = state.keyword;
  $list.innerHTML = notices.map(n => {
    const tags = [
      n.is_985 ? `<span class="tag tag-985">985</span>` : "",
      n.is_211 ? `<span class="tag tag-211">211</span>` : "",
    ].join("");

    const titleHL  = highlight(n.title,       kw);
    const schoolHL = highlight(n.school_name, kw);
    const sumHL    = n.summary
      ? highlight(n.summary.slice(0, 120) + (n.summary.length > 120 ? "..." : ""), kw)
      : "";

    return `
<div class="notice-card type-${n.notice_type}">
  <div class="card-left">
    <div class="school-name">${schoolHL}</div>
    <div class="school-tags">${tags}</div>
    ${n.department ? `<div style="font-size:12px;color:#7F8C8D;margin-top:4px">${esc(n.department)}</div>` : ""}
  </div>
  <div class="card-body">
    <div class="card-title">
      ${n.url
        ? `<a href="${esc(n.url)}" target="_blank" rel="noopener">${titleHL}</a>`
        : titleHL
      }
    </div>
    <div class="card-meta">
      <span>Published: ${fmtDate(n.publish_date)}</span>
      ${n.deadline ? `<span>Deadline: <strong style="color:#E74C3C">${fmtDate(n.deadline)}</strong></span>` : ""}
      <span>Crawled: ${n.crawl_time ? n.crawl_time.slice(0,10) : "--"}</span>
    </div>
    ${sumHL ? `<div class="card-summary">${sumHL}</div>` : ""}
  </div>
  <div class="card-right">
    <div class="type-badge ${badgeClass(n.notice_type)}">${esc(n.type_label)}</div>
    ${n.deadline ? `<div class="deadline-text">Due ${fmtDate(n.deadline)}</div>` : ""}
  </div>
</div>`;
  }).join("");
}

// ---------------------------------------------------------------------------
// Pagination
// ---------------------------------------------------------------------------
function renderPagination(cur, total) {
  if (total <= 1) { $pages.innerHTML = ""; return; }

  const R = 2;
  const all = [];

  if (cur > R + 2)      { all.push(1); all.push("..."); }
  else                  { for (let i = 1; i < Math.min(cur - R, 2); i++) all.push(i); }
  for (let i = Math.max(1, cur - R); i <= Math.min(total, cur + R); i++) all.push(i);
  if (cur < total - R - 1) { all.push("..."); all.push(total); }
  else { for (let i = Math.max(cur + R + 1, total - 1); i <= total; i++) { if (!all.includes(i)) all.push(i); } }

  $pages.innerHTML = [
    `<button class="page-btn" onclick="goPage(${cur-1})" ${cur<=1?"disabled":""}>&#8249;</button>`,
    ...all.map(p => p === "..."
      ? `<span class="page-btn" style="cursor:default">...</span>`
      : `<button class="page-btn ${p===cur?"active":""}" onclick="goPage(${p})">${p}</button>`
    ),
    `<button class="page-btn" onclick="goPage(${cur+1})" ${cur>=total?"disabled":""}>&#8250;</button>`,
  ].join("");
}

function goPage(p) {
  state.page = Math.max(1, Math.min(p, state.pages));
  loadNotices();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

// ---------------------------------------------------------------------------
// Filter event handlers
// ---------------------------------------------------------------------------
// Type chips
document.getElementById("typeChips").addEventListener("click", e => {
  const chip = e.target.closest(".chip");
  if (!chip) return;
  document.querySelectorAll("#typeChips .chip").forEach(c => c.classList.remove("active"));
  chip.classList.add("active");
  state.type = chip.dataset.value;
  state.page = 1;
  loadNotices();
});

// 985 / 211 chips
document.getElementById("chip985").addEventListener("click", function () {
  state.is985 = state.is985 === "1" ? "" : "1";
  this.classList.toggle("active", state.is985 === "1");
  state.page = 1; loadNotices();
});
document.getElementById("chip211").addEventListener("click", function () {
  state.is211 = state.is211 === "1" ? "" : "1";
  this.classList.toggle("active", state.is211 === "1");
  state.page = 1; loadNotices();
});

// Search
document.getElementById("btnSearch").addEventListener("click", doSearch);
document.getElementById("inputKeyword").addEventListener("keydown", e => {
  if (e.key === "Enter") doSearch();
});
function doSearch() {
  state.keyword = document.getElementById("inputKeyword").value.trim();
  state.page    = 1;
  loadNotices();
}

// Reset
document.getElementById("btnReset").addEventListener("click", () => {
  document.getElementById("inputKeyword").value    = "";
  document.getElementById("selectSchool").value    = "";
  document.getElementById("selectSort").value      = "publish_date";
  document.getElementById("dateFrom").value        = "";
  document.getElementById("dateTo").value          = "";
  document.querySelectorAll("#typeChips .chip").forEach((c, i) => c.classList.toggle("active", i === 0));
  document.getElementById("chip985").classList.remove("active");
  document.getElementById("chip211").classList.remove("active");
  Object.assign(state, {
    keyword:"", type:"all", school:"", is985:"", is211:"",
    dateFrom:"", dateTo:"", sortBy:"publish_date", order:"desc", page:1,
  });
  loadNotices();
});

// School / sort / date
document.getElementById("selectSchool").addEventListener("change", e => { state.school = e.target.value; state.page=1; loadNotices(); });
document.getElementById("selectSort").addEventListener("change",   e => { state.sortBy = e.target.value; state.page=1; loadNotices(); });
document.getElementById("dateFrom").addEventListener("change",     e => { state.dateFrom = e.target.value; state.page=1; loadNotices(); });
document.getElementById("dateTo").addEventListener("change",       e => { state.dateTo   = e.target.value; state.page=1; loadNotices(); });

// ---------------------------------------------------------------------------
// Export Excel
// ---------------------------------------------------------------------------
document.getElementById("btnExport").addEventListener("click", () => {
  const p = new URLSearchParams({
    keyword: state.keyword, type: state.type, school: state.school,
    is985: state.is985, is211: state.is211,
    date_from: state.dateFrom, date_to: state.dateTo,
    sort_by: state.sortBy,
  });
  window.location.href = `/api/export/excel?${p}`;
  showToast("Generating Excel file - download will start shortly.");
});

// ---------------------------------------------------------------------------
// Refresh Data modal
// ---------------------------------------------------------------------------
document.getElementById("btnScrape").addEventListener("click", () => {
  const modal = document.getElementById("scrapeModal");
  const bar   = document.getElementById("scrapeProgress");
  modal.style.display = "flex";
  bar.classList.remove("animating");
  bar.style.width = "0%";
  document.getElementById("scrapeMsg").textContent = "Select scope and click Start.";
  document.getElementById("confirmScrape").disabled = false;
});

document.getElementById("cancelScrape").addEventListener("click", () => {
  document.getElementById("scrapeModal").style.display = "none";
});

// Scope chips inside scrape modal
document.getElementById("scrapeChips").addEventListener("click", e => {
  const chip = e.target.closest(".chip");
  if (!chip) return;
  document.querySelectorAll("#scrapeChips .chip").forEach(c => c.classList.remove("active"));
  chip.classList.add("active");
  state.scrapeScope = chip.dataset.scope;
});

document.getElementById("confirmScrape").addEventListener("click", async () => {
  const bar = document.getElementById("scrapeProgress");
  bar.classList.add("animating");
  document.getElementById("scrapeMsg").textContent = "Scraping in progress - this may take a few minutes...";
  document.getElementById("confirmScrape").disabled = true;

  try {
    const body = state.scrapeScope === "985" ? { type: "all" } : {};
    const res  = await fetch("/api/scrape", {
      method:  "POST",
      headers: { "Content-Type": "application/json" },
      body:    JSON.stringify(body),
    });
    const data = await res.json();
    if (data.error) throw new Error(data.error);
    showToast("Scrape job started in the background.", 3000);
    document.getElementById("scrapeModal").style.display = "none";
    pollScrapeStatus();
  } catch (e) {
    document.getElementById("scrapeMsg").textContent = "Failed to start: " + e.message;
    document.getElementById("confirmScrape").disabled = false;
  }
});

// ---------------------------------------------------------------------------
// Poll scrape status
// ---------------------------------------------------------------------------
let _pollTimer = null;
function pollScrapeStatus() {
  if (_pollTimer) clearInterval(_pollTimer);
  _pollTimer = setInterval(async () => {
    try {
      const st = await fetch("/api/scrape/status").then(r => r.json());
      $dot.className    = "dot " + (st.running ? "dot-running" : "dot-idle");
      $dotText.textContent = st.running ? "Scraping..." : (st.progress || "Idle");
      if (st.last_run) $lastUpd.textContent = "Last update: " + st.last_run;
      if (!st.running) {
        clearInterval(_pollTimer);
        if (st.last_run) { loadNotices(); showToast("Data refreshed."); }
      }
    } catch (e) { /* ignore polling errors */ }
  }, 3000);
}

// ---------------------------------------------------------------------------
// Stats modal
// ---------------------------------------------------------------------------
document.getElementById("btnStats").addEventListener("click", async () => {
  document.getElementById("statsModal").style.display = "flex";
  document.getElementById("statsBody").innerHTML = '<div class="spinner"></div>';

  try {
    const st = await fetch("/api/stats").then(r => r.json());

    const typeRows   = Object.entries(st.by_type || {})
      .map(([k,v]) => `<div class="stat-item"><span>${esc(k)}</span><span>${v}</span></div>`).join("");

    const schoolRows = (st.top_schools || []).slice(0, 10)
      .map(([name,cnt]) => `<div class="stat-item"><span>${esc(name)}</span><span>${cnt}</span></div>`).join("");

    const monthRows  = (st.by_month || []).slice(-6).reverse()
      .map(([ym,cnt]) => `<div class="stat-item"><span>${ym}</span><span>${cnt}</span></div>`).join("");

    document.getElementById("statsBody").innerHTML = `
<div class="stats-grid">
  <div class="stat-block" style="grid-column:span 2;text-align:center">
    <h3>Total Notices</h3>
    <div class="stat-big">${st.total}</div>
    <div style="font-size:13px;color:#7F8C8D">Last update: ${st.last_update || "--"}</div>
  </div>
  <div class="stat-block">
    <h3>By Type</h3>
    ${typeRows || "<p style='color:#aaa;font-size:13px'>No data yet</p>"}
  </div>
  <div class="stat-block">
    <h3>By Month (last 6)</h3>
    ${monthRows || "<p style='color:#aaa;font-size:13px'>No data yet</p>"}
  </div>
  <div class="stat-block" style="grid-column:span 2">
    <h3>Top 10 Schools</h3>
    <div style="columns:2;gap:16px">
      ${schoolRows || "<p style='color:#aaa;font-size:13px'>No data yet</p>"}
    </div>
  </div>
</div>`;
  } catch (e) {
    document.getElementById("statsBody").innerHTML = "<p>Failed to load stats.</p>";
  }
});

document.getElementById("closeStats").addEventListener("click", () => {
  document.getElementById("statsModal").style.display = "none";
});
document.getElementById("statsModal").addEventListener("click", e => {
  if (e.target === document.getElementById("statsModal"))
    document.getElementById("statsModal").style.display = "none";
});

// ---------------------------------------------------------------------------
// Init
// ---------------------------------------------------------------------------
(async function init() {
  await loadSchools();
  await loadNotices();

  try {
    const st = await fetch("/api/scrape/status").then(r => r.json());
    if (st.last_run) $lastUpd.textContent = "Last update: " + st.last_run;
    if (st.running) { $dot.className = "dot dot-running"; pollScrapeStatus(); }
  } catch (e) { /* ignore */ }
})();
