/* MoF Shield (درع المالية) — impersonation-site dashboard */
(() => {
  const T = {
    ar: {
      title: "درع المالية — وزارة المالية", org: "وزارة المالية", orgSub: "جمهورية مصر العربية", heading: "درع المالية", subtitle: "كشف المواقع والصفحات التي تنتحل صفة الوزارة، وفحصها، ومتابعتها حتى تُغلق",
      navMonitor: "الرصد الإعلامي", navShield: "درع المالية",
      exports: "تصدير", expBlock: "قائمة الحجب (نص)", expRpz: "ملف RPZ لمزودي الإنترنت",
      scan: "فحص الآن", scanning: "جارٍ الفحص…",
      checkTitle: "تحقق من رابط", checkHint: "الصق أي رابط أو اسم موقع مشبوه — يُفحص فوراً ويُضاف للسجل.", checkBtn: "افحص",
      checking: "جارٍ فحص الموقع… قد يستغرق حتى ٣٠ ثانية",
      sites: "سجل المواقع", search: "بحث في النطاقات والعناوين…",
      thDomain: "الموقع", thStatus: "الحالة", thScore: "درجة الخطورة", thSource: "المصدر", thSeen: "أول ظهور", thUp: "يعمل؟", thReports: "البلاغات",
      k_total: "مواقع مرصودة", k_unauth: "غير مصرح به", k_review: "قيد الفحص", k_watch: "تحت المراقبة", k_down: "أُغلقت", k_ttd: "متوسط زمن الإغلاق",
      hours: "ساعة", none: "—",
      unauthorized: "غير مصرح به", review: "قيد الفحص", watch: "تحت المراقبة", official: "رسمي", unreachable: "غير متاح", platform: "منصة تواصل", all: "الكل",
      src_certificate: "سجل الشهادات", "src_social-link": "رابط في منشور", src_lookalike: "اسم مشابه", src_manual: "فحص يدوي", src_test: "اختبار",
      up: "يعمل", downTxt: "متوقف",
      lastScan: "آخر فحص", phase: { ct: "قراءة سجلات الشهادات", links: "فحص الروابط في المنشورات", lookalikes: "توليد وفحص الأسماء المشابهة", recheck: "إعادة فحص المواقع الموسومة" },
      newFlags: "حالات جديدة", candidates: "مرشح", checked: "تم فحصه", neverScanned: "لم يُشغّل فحص بعد — يعمل تلقائياً كل ساعة.",
      breakdown: "لماذا هذه الدرجة", details: "بيانات الموقع", indicators: "مؤشرات الاحتيال", takedown: "الإزالة والبلاغات", history: "السجل",
      ip: "عنوان IP", host: "الاستضافة", hostAbuse: "بريد بلاغات الاستضافة", registrar: "مسجل النطاق", regAbuse: "بريد بلاغات المسجل",
      created: "تاريخ التسجيل", finalUrl: "الرابط النهائي", pageTitle: "عنوان الصفحة", phones: "أرقام هواتف", payLinks: "روابط دفع", emails: "بريد إلكتروني",
      recheck: "إعادة الفحص", confirm: "تأكيد: غير مصرح به", markOfficial: "رسمي (خطأ في الرصد)", markWatch: "إلى المراقبة", evidence: "تحميل ملف الأدلة",
      openForm: "فتح النموذج", copyEmail: "نسخ نص البلاغ", markSent: "تم الإرسال", sentAt: "أُرسل",
      emailAr: "نص البلاغ (عربي)", emailEn: "نص البلاغ (إنجليزي)",
      humanNote: "البلاغات الخارجية لا تُرسل تلقائياً: افتح كل قناة، أرسل البلاغ بعد المراجعة، ثم اضغط «تم الإرسال» ليُسجَّل.",
      warnTitle: "نص التحذير المعتمد للجمهور", copy: "نسخ", copied: "تم النسخ",
      key: { logo_or_design: "يستخدم شعار الوزارة أو اسمها", name_lookalike: "اسم النطاق يشبه الوزارة", asks_sensitive: "يطلب بيانات بطاقة/رمز تحقق/تحويل", scam_phrases: "عبارات احتيال معروفة", young_domain: "نطاق حديث التسجيل", brand_mention: "يذكر اسم الوزارة", official: "ضمن القائمة الرسمية" },
      empty: "لا توجد مواقع في هذه الفئة.",
      footnote: "يقرأ النظام كود HTML فقط دون تشغيل أي سكربت أو تنزيل ملفات. الوسم «غير مصرح به» يحتاج إشارتين مستقلتين على الأقل؛ وأي إجراء خارجي يتطلب موافقة بشرية.",
    },
    en: {
      title: "MoF Shield — Ministry of Finance", org: "Ministry of Finance", orgSub: "Arab Republic of Egypt", heading: "MoF Shield", subtitle: "Find sites and pages impersonating the Ministry, inspect them, and follow them until they close",
      navMonitor: "Media monitor", navShield: "MoF Shield",
      exports: "Export", expBlock: "Blocklist (text)", expRpz: "RPZ file for ISPs",
      scan: "Scan now", scanning: "Scanning…",
      checkTitle: "Check a link", checkHint: "Paste any suspicious link or domain — it is inspected immediately and added to the register.", checkBtn: "Check",
      checking: "Inspecting the site… can take up to 30 seconds",
      sites: "Site register", search: "Search domains and titles…",
      thDomain: "Site", thStatus: "Status", thScore: "Risk score", thSource: "Source", thSeen: "First seen", thUp: "Up?", thReports: "Reports",
      k_total: "Sites detected", k_unauth: "Unauthorized", k_review: "Under review", k_watch: "Watching", k_down: "Taken down", k_ttd: "Median time to takedown",
      hours: "h", none: "—",
      unauthorized: "Unauthorized", review: "Under review", watch: "Watching", official: "Official", unreachable: "Unreachable", platform: "Social platform", all: "All",
      src_certificate: "Certificate log", "src_social-link": "Link in a post", src_lookalike: "Look-alike name", src_manual: "Manual check", src_test: "Test",
      up: "Up", downTxt: "Down",
      lastScan: "Last scan", phase: { ct: "reading certificate logs", links: "checking links found in posts", lookalikes: "generating & checking look-alike names", recheck: "re-checking flagged sites" },
      newFlags: "new flags", candidates: "candidates", checked: "checked", neverScanned: "No scan yet — runs automatically every hour.",
      breakdown: "Why this score", details: "Site details", indicators: "Fraud indicators", takedown: "Takedown & reports", history: "History",
      ip: "IP address", host: "Hosting", hostAbuse: "Hosting abuse email", registrar: "Registrar", regAbuse: "Registrar abuse email",
      created: "Registered", finalUrl: "Final URL", pageTitle: "Page title", phones: "Phone numbers", payLinks: "Payment links", emails: "Emails",
      recheck: "Re-check", confirm: "Confirm: unauthorized", markOfficial: "Official (false positive)", markWatch: "Move to watch", evidence: "Download evidence file",
      openForm: "Open form", copyEmail: "Copy report text", markSent: "Mark sent", sentAt: "Sent",
      emailAr: "Report text (Arabic)", emailEn: "Report text (English)",
      humanNote: "External reports are never sent automatically: open each channel, send after review, then press “Mark sent” so it is logged.",
      warnTitle: "Approved public warning text", copy: "Copy", copied: "Copied",
      key: { logo_or_design: "Uses Ministry logo or name", name_lookalike: "Domain resembles the Ministry", asks_sensitive: "Asks for card / OTP / transfer", scam_phrases: "Known scam wording", young_domain: "Recently registered domain", brand_mention: "Mentions the Ministry", official: "On the official allowlist" },
      empty: "No sites in this category.",
      footnote: "The scanner reads HTML only — it never runs scripts or downloads files. An “Unauthorized” label needs at least two independent signals; any external action requires human approval.",
    },
  };
  const COLOR = { unauthorized: "var(--unauth)", review: "var(--review)", watch: "var(--watch)", official: "var(--official)", unreachable: "var(--down)", platform: "var(--down)" };

  const store = { get(k, d) { try { return localStorage.getItem(k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const state = { lang: store.get("lang", "ar"), status: "", q: "", warning: {}, poll: null, open: null };
  const $ = (s) => document.querySelector(s);
  const t = (k) => T[state.lang][k] ?? k;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const nf = (n) => (n == null ? "—" : new Intl.NumberFormat(state.lang === "ar" ? "ar-EG" : "en-US").format(n));
  const api = async (url, opts) => (await fetch(url, opts)).json();
  const post = (url, body) => api(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body || {}) });
  function rel(iso) {
    if (!iso) return "—";
    const diff = (Date.now() - new Date(iso)) / 1000, rtf = new Intl.RelativeTimeFormat(state.lang === "ar" ? "ar-EG" : "en", { numeric: "auto" });
    if (diff < 3600) return rtf.format(-Math.max(1, Math.round(diff / 60)), "minute");
    if (diff < 86400) return rtf.format(-Math.round(diff / 3600), "hour");
    return rtf.format(-Math.round(diff / 86400), "day");
  }
  const date = (iso) => (iso ? new Date(iso).toLocaleString(state.lang === "ar" ? "ar-EG" : "en-GB", { dateStyle: "medium", timeStyle: "short" }) : "—");
  const pill = (s) => `<span class="pill st-${s}">${esc(t(s))}</span>`;
  const toast = (msg) => { const el = $("#toast"); el.textContent = msg; el.hidden = false; clearTimeout(el._t); el._t = setTimeout(() => (el.hidden = true), 2200); };
  const copy = async (txt) => { try { await navigator.clipboard.writeText(txt); toast(t("copied")); } catch { toast("⚠"); } };

  function applyLang() {
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach((el) => (el.textContent = t(el.dataset.i18n)));
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => (el.placeholder = t(el.dataset.i18nPh)));
    $("#lang").textContent = state.lang === "ar" ? "EN" : "عربي";
    document.title = t("title");
    $("#warnText").textContent = state.warning[state.lang] || "";
  }

  /* ---------------- overview ---------------- */
  async function loadOverview() {
    const d = await api("/api/shield/overview");
    state.warning = d.warning || {}; $("#warnText").textContent = state.warning[state.lang] || "";
    const m = d.metrics, c = m.counts || {};
    const cards = [
      ["k_total", nf(m.total), ""], ["k_unauth", nf(c.unauthorized || 0), "unauth"], ["k_review", nf(c.review || 0), "review"],
      ["k_watch", nf(c.watch || 0), ""], ["k_down", nf(m.taken_down), "down"],
      ["k_ttd", m.median_hours_to_takedown == null ? "—" : `${nf(m.median_hours_to_takedown)} ${t("hours")}`, ""],
    ];
    $("#kpis").innerHTML = cards.map(([k, v, cls]) => `<div class="kpi ${cls}"><div class="lbl">${t(k)}</div><div class="val">${v}</div></div>`).join("");
    const s = d.state;
    const b = $("#scanBtn"); b.disabled = s.running; b.classList.toggle("running", s.running);
    b.querySelector("[data-i18n]").textContent = s.running ? t("scanning") : t("scan");
    if (s.running) {
      const ph = (s.phase || "").startsWith("inspecting") ? s.phase.replace("inspecting", "…") : (t("phase")[s.phase] || s.phase || "");
      $("#scanLine").innerHTML = `<span class="spin"></span>${t("scanning")} ${esc(ph)}`;
      if (!state.poll) state.poll = setInterval(async () => { await loadOverview(); loadSites(); }, 4000);
    } else {
      if (state.poll) { clearInterval(state.poll); state.poll = null; }
      const sm = s.last_summary;
      $("#scanLine").innerHTML = s.last_finished
        ? `${t("lastScan")}: ${rel(s.last_finished)}${sm ? ` · ${nf(sm.candidates)} ${t("candidates")} · ${nf(sm.checked)} ${t("checked")} · <b>${nf(sm.new_flags)}</b> ${t("newFlags")}` : ""}${s.error ? ` · ${esc(s.error)}` : ""}`
        : t("neverScanned");
    }
    const counts = { "": m.total - (c.official || 0), ...c };
    $("#statusChips").innerHTML = ["", "unauthorized", "review", "watch", "unreachable", "official"].map((st) =>
      `<button class="chip-btn ${state.status === st ? "on" : ""}" data-st="${st}" aria-pressed="${state.status === st}">${st ? `<i style="background:${COLOR[st]}"></i>` : ""}${t(st || "all")} ${nf(counts[st] || 0)}</button>`).join("");
  }

  /* ---------------- table ---------------- */
  async function loadSites() {
    const p = new URLSearchParams(); if (state.status) p.set("status", state.status); if (state.q) p.set("q", state.q);
    const d = await api("/api/shield/sites?" + p);
    $("#rows").innerHTML = d.sites.length ? d.sites.map((s) => `<tr data-d="${esc(s.domain)}">
      <td class="dom-cell">${esc(s.domain)}${s.title ? `<small dir="auto">${esc(s.title)}</small>` : ""}</td>
      <td>${pill(s.status)}</td>
      <td><div class="scorebar"><div class="track"><div class="fill" style="width:${s.score}%;background:${COLOR[s.status] || "var(--watch)"}"></div></div><b>${nf(s.score)}</b></div></td>
      <td>${esc(t("src_" + s.source))}</td>
      <td title="${esc(date(s.first_seen))}">${rel(s.first_seen)}</td>
      <td>${s.taken_down_at ? `<span class="updot"><i style="background:var(--official)"></i>${t("downTxt")}</span>` : s.is_up ? `<span class="updot"><i style="background:var(--unauth)"></i>${t("up")}</span>` : `<span class="updot"><i style="background:var(--down)"></i>${t("downTxt")}</span>`}</td>
      <td>${s.reports_sent ? nf(s.reports_sent) : "—"}</td></tr>`).join("")
      : `<tr><td colspan="7" class="empty">${t("empty")}</td></tr>`;
  }
  $("#rows").addEventListener("click", (e) => { const tr = e.target.closest("tr[data-d]"); if (tr) openSite(tr.dataset.d); });
  $("#statusChips").addEventListener("click", (e) => { const b = e.target.closest(".chip-btn"); if (!b) return; state.status = b.dataset.st; loadOverview(); loadSites(); });
  let deb; $("#q").addEventListener("input", (e) => { clearTimeout(deb); deb = setTimeout(() => { state.q = e.target.value.trim(); loadSites(); }, 250); });

  /* ---------------- checker ---------------- */
  $("#checkForm").addEventListener("submit", async (e) => {
    e.preventDefault();
    const url = $("#checkUrl").value.trim(); if (!url) return;
    $("#checkBtn").disabled = true;
    $("#checkResult").innerHTML = `<div class="verdict"><span class="spin"></span><div>${t("checking")}</div></div>`;
    try {
      const r = await post("/api/shield/check", { url });
      if (r.error) { $("#checkResult").innerHTML = `<div class="verdict"><div>${esc(r.error)}</div></div>`; return; }
      $("#checkResult").innerHTML = `<div class="verdict">
        <div class="big st-${r.status}">${esc(t(r.status))}${r.score != null && r.status !== "official" && r.status !== "platform" ? `<small>${nf(r.score)} / ${nf(100)}</small>` : ""}</div>
        <div><div class="dom">${esc(r.domain)}</div>${r.message ? `<div class="hint">${esc(r.message)}</div>` : ""}
        ${(r.breakdown || []).filter((b) => b.points).map((b) => `<div class="hint">${esc(t("key")[b.key] || b.key)} · +${nf(b.points)}</div>`).join("")}
        ${r.status !== "platform" ? `<button class="btn ghost small" style="margin-top:6px" data-open="${esc(r.domain)}">${t("details")}</button>` : ""}</div></div>`;
      loadOverview(); loadSites();
    } finally { $("#checkBtn").disabled = false; }
  });
  $("#checkResult").addEventListener("click", (e) => { const b = e.target.closest("[data-open]"); if (b) openSite(b.dataset.open); });

  /* ---------------- drawer ---------------- */
  async function openSite(domain) {
    state.open = domain;
    const [s, pkg] = await Promise.all([api(`/api/shield/site/${encodeURIComponent(domain)}`), api(`/api/shield/site/${encodeURIComponent(domain)}/takedown`)]);
    const ind = s.indicators || {};
    const sent = Object.fromEntries((s.reports_sent || []).map((r) => [r.channel, r.at]));
    const info = [["finalUrl", s.final_url || s.url], ["pageTitle", s.title], ["ip", s.ip], ["host", s.host_org], ["hostAbuse", s.host_abuse],
      ["registrar", s.registrar], ["regAbuse", s.registrar_abuse], ["created", s.created ? date(s.created) : null]];
    const flagged = ["unauthorized", "review"].includes(s.status);
    $("#drawerBody").innerHTML = `
      <div class="dr-head"><div><h3>${esc(s.domain)}</h3><div class="dr-score">${pill(s.status)}
        <span><b>${nf(s.score)}</b> <span class="hint">/ ${nf(100)}</span></span></div></div>
        <button class="x" id="closeDr" aria-label="Close"><svg class="i" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
      <div class="actions">
        <button class="btn ghost small" data-act="recheck">${t("recheck")}</button>
        ${s.status !== "unauthorized" ? `<button class="btn danger small" data-act="unauthorized">${t("confirm")}</button>` : ""}
        ${s.status !== "watch" ? `<button class="btn ghost small" data-act="watch">${t("markWatch")}</button>` : ""}
        ${s.status !== "official" ? `<button class="btn ok small" data-act="official">${t("markOfficial")}</button>` : ""}
        <a class="btn ghost small" href="/api/shield/site/${encodeURIComponent(s.domain)}/evidence.zip">${t("evidence")}</a>
      </div>
      <div class="dr-sec"><h4>${t("breakdown")}</h4><div class="dr-list">${(s.breakdown || []).map((b) => `<div class="bd-row"><span class="k">${esc(t("key")[b.key] || b.key)}</span>
        <span class="pts">${b.points ? "+" + nf(b.points) : "·"}</span><span class="ev">${esc(b.evidence)}</span></div>`).join("") || `<div class="hint" style="padding:10px 0">—</div>`}</div></div>
      <div class="dr-sec"><h4>${t("details")}</h4><dl class="info-grid dr-list">${info.map(([k, v]) => `<dt>${t(k)}</dt><dd>${esc(v || "—")}</dd>`).join("")}</dl></div>
      ${(ind.phones || []).length + (ind.payment_links || []).length + (ind.emails || []).length ? `<div class="dr-sec"><h4>${t("indicators")}</h4><dl class="info-grid dr-list">
        ${ind.phones?.length ? `<dt>${t("phones")}</dt><dd>${ind.phones.map(esc).join("<br>")}</dd>` : ""}
        ${ind.payment_links?.length ? `<dt>${t("payLinks")}</dt><dd>${ind.payment_links.map(esc).join("<br>")}</dd>` : ""}
        ${ind.emails?.length ? `<dt>${t("emails")}</dt><dd>${ind.emails.map(esc).join("<br>")}</dd>` : ""}</dl></div>` : ""}
      ${flagged ? `<div class="dr-sec"><h4>${t("takedown")}</h4><div class="note-box">${t("humanNote")}</div><div class="dr-list">
        ${pkg.channels.map((c) => `<div class="chan"><span>${esc(c.label)}${c.to ? `<br><small class="hint" dir="ltr">${esc(c.to)}</small>` : ""}</span>
          ${c.url ? `<a class="btn ghost small" href="${esc(c.url)}" target="_blank" rel="noopener">${t("openForm")}</a>` : c.type === "email" && c.to ? `<button class="btn ghost small" data-copy="email_${state.lang}">${t("copyEmail")}</button>` : "<span></span>"}
          ${sent[c.id] ? `<span class="sent">${t("sentAt")} ${rel(sent[c.id])}</span>` : `<button class="btn ghost small" data-sent="${c.id}">${t("markSent")}</button>`}</div>`).join("")}</div>
        <h4 style="margin-top:12px">${t("emailAr")}</h4><textarea class="email-box" dir="rtl" readonly>${esc(pkg.email_ar)}</textarea>
        <h4 style="margin-top:8px">${t("emailEn")}</h4><textarea class="email-box" dir="ltr" readonly>${esc(pkg.email_en)}</textarea></div>` : ""}
      <div class="dr-sec"><h4>${t("history")}</h4><ul class="ev-list dr-list">${(s.events || []).map((e) => `<li><b>${date(e.at)}</b>${esc(e.event)} — ${esc(e.detail)}</li>`).join("")}</ul></div>`;
    $("#drawer").classList.add("open"); $("#scrim").classList.add("open");
    $("#drawerBody").dataset.pkg = JSON.stringify({ email_ar: pkg.email_ar, email_en: pkg.email_en });
  }
  function closeDrawer() { $("#drawer").classList.remove("open"); $("#scrim").classList.remove("open"); state.open = null; }
  $("#scrim").addEventListener("click", closeDrawer);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });
  $("#drawerBody").addEventListener("click", async (e) => {
    if (e.target.closest("#closeDr")) return closeDrawer();
    const d = state.open;
    const act = e.target.closest("[data-act]")?.dataset.act;
    if (act === "recheck") { e.target.disabled = true; await post(`/api/shield/site/${encodeURIComponent(d)}/recheck`); }
    else if (act) { await post(`/api/shield/site/${encodeURIComponent(d)}/status`, { status: act }); }
    const sentCh = e.target.closest("[data-sent]")?.dataset.sent;
    if (sentCh) await post(`/api/shield/site/${encodeURIComponent(d)}/reported`, { channel: sentCh });
    const cp = e.target.closest("[data-copy]")?.dataset.copy;
    if (cp) return copy(JSON.parse($("#drawerBody").dataset.pkg)[cp]);
    if (act || sentCh) { await openSite(d); loadOverview(); loadSites(); }
  });

  /* ---------------- top bar ---------------- */
  $("#scanBtn").addEventListener("click", async () => { await post("/api/shield/scan", { full: false }); loadOverview(); });
  $("#lang").addEventListener("click", () => { state.lang = state.lang === "ar" ? "en" : "ar"; store.set("lang", state.lang); applyLang(); loadOverview(); loadSites(); if (state.open) openSite(state.open); });
  $("#theme").addEventListener("click", () => {
    const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = cur === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = next; store.set("theme", next);
  });
  $("#exportBtn").addEventListener("click", (e) => { e.stopPropagation(); $("#exportPop").hidden = !$("#exportPop").hidden; });
  document.addEventListener("click", () => ($("#exportPop").hidden = true));
  $("#copyWarn").addEventListener("click", () => copy(state.warning[state.lang] || ""));

  const th = store.get("theme", null); if (th) document.documentElement.dataset.theme = th;
  applyLang(); loadOverview(); loadSites();
  setInterval(() => { if (!state.poll) { loadOverview(); loadSites(); } }, 60000);
})();
