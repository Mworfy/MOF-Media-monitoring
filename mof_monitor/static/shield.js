/* MoF Shield (درع المالية) — impersonation-site dashboard */
(() => {
  const T = {
    ar: {
      title: "درع المالية — وزارة المالية", org: "وزارة المالية", orgSub: "جمهورية مصر العربية", heading: "درع المالية", subtitle: "كشف المواقع والصفحات التي تنتحل صفة الوزارة، وفحصها، ومتابعتها حتى تُغلق",
      navMonitor: "الرصد الإعلامي", navMinister: "الوزير", navShield: "درع المالية",
      vRegister: "سجل المواقع", vServers: "الخوادم المشبوهة", vCaptures: "الالتقاطات",
      capTitle: "كل الالتقاطات", capHint: "كل صفحة فتحها ماسحنا — ابحث بالنطاق أو IP أو العنوان أو اسم ملف أو بصمة sha256",
      capSearch: "نطاق، IP، عنوان، اسم ملف، أو بصمة sha256…", engine: "المحرك", notInRegister: "غير مسجل في الدرع",
      tRequests: "الطلبات", tFiles: "الملفات وبصماتها", tDomains: "النطاقات والخوادم", tRedirects: "التحويلات",
      url: "الرابط", type: "النوع", size: "الحجم", file: "الملف", hash: "البصمة", seenOn: "ظهر في", otherSites: "مواقع أخرى", httpStatus: "رمز الاستجابة",
      tlsIssuer: "مُصدر الشهادة", tlsFrom: "صدرت الشهادة", captures: "الالتقاطات السابقة", har: "تحميل سجل HAR", none: "لا توجد بيانات.",
      sameKit: "نفس ملفات الحزمة", looksSame: "نفس الشكل", sameIcon: "نفس الأيقونة", relHint: "اضغط على أي بصمة أو خادم للبحث عنه في كل الالتقاطات",
      exports: "تصدير", expBlock: "قائمة الحجب (نص)", expRpz: "ملف RPZ لمزودي الإنترنت",
      scan: "فحص الآن", scanning: "جارٍ الفحص…",
      checkTitle: "افحص رابطاً", checkHint: "الصق أي رابط مشبوه: يفتحه ماسحنا المعزول كهاتف مصري قادم من إعلان فيسبوك، ويلتقط كل ما تحمّله الصفحة، ثم يقيّمه الدرع ويضيفه للسجل.", checkBtn: "افحص",
      checking: "جارٍ الالتقاط والتقييم… قد يستغرق حتى دقيقة",
      sites: "سجل المواقع", search: "بحث في النطاقات والعناوين…",
      thDomain: "الموقع", thStatus: "الحالة", thScore: "درجة الخطورة", thSource: "المصدر", thCreated: "تاريخ الإنشاء", thSeen: "أول ظهور", thUp: "يعمل؟", thReports: "البلاغات",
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
      key: { same_kit: "نفس حزمة احتيال مؤكدة (من الالتقاط)", logo_or_design: "يستخدم شعار الوزارة أو اسمها", name_lookalike: "اسم النطاق يشبه الوزارة", asks_sensitive: "يطلب بيانات بطاقة/رمز تحقق/تحويل", scam_phrases: "عبارات احتيال معروفة", young_domain: "نطاق حديث التسجيل", brand_mention: "يذكر اسم الوزارة في الصفحة", official: "ضمن القائمة الرسمية", gov_claim: "يدّعي أنه خدمة حكومية رسمية", funnel_url: "رابط إعلان احتيالي (lander/preland)", security_blocked: "محجوب بالفعل كموقع ضار", captured: "محتوى التقطه urlscan", scanned: "فحص MoF Scanner", news_site: "موقع إخباري (ليس انتحالاً)", shared_server: "على خادم يستضيف مواقع احتيال مؤكدة", kept: "الدليل السابق محفوظ", rendered: "صفحة تُبنى بالسكربت (عُرضت في متصفح معزول)", other_country: "يخص دولة أخرى" },
      empty: "لا توجد مواقع في هذه الفئة.",
      daysOld: "يوماً", today: "اليوم", unknownDate: "غير معروف (لم يُتح سجل التسجيل)",
      threats: "التهديدات", media: "مواقع إخبارية", linked: "مرتبط بخادم احتيال", server: "خادم",
      serversTitle: "خوادم مشبوهة", serversHint: "خوادم تستضيف مواقع احتيال مؤكدة — كل ما عليها يُفحص تلقائياً",
      showSites: "عرض مواقعه", srvDomains: "نطاق", firstSeen: "أول ظهور",
      upNow: "يعمل الآن", downNow: "متوقف", takenDown: "أُغلق",
      ourScan: "الالتقاط (ماسحنا الخاص)", scannedAt: "فُحص", server: "الخادم", requestsN: "طلب", domainsN: "نطاق",
      ourShot: "لقطة الصفحة من فحصنا", redirects: "سلسلة التحويل", contacted: "النطاقات التي اتصلت بها الصفحة", fingerprint: "بصمة الصفحة",
      noScan: "لم يُفحص بعد بالماسح الخاص.", scanNow: "افحص الآن", lookyloo: "لقطة Lookyloo المستقلة",
      relatedTitle: "مواقع مرتبطة", samePage: "نفس الصفحة", sameServer: "نفس الخادم",
      src_openphish: "OpenPhish", src_phishstats: "PhishStats", "src_same-server": "نفس الخادم (مسح الخوادم)", "src_name-family": "عائلة أسماء (سجل الشهادات)",
      siteLink: "رابط الموقع", visit: "فتح الموقع", copyLink: "نسخ الرابط", urlscanRecord: "سجل urlscan (آمن)",
      visitTip: "فتح الموقع المشبوه في نافذة جديدة — لا تُدخل أي بيانات",
      visitWarn: "تحذير: هذا موقع احتيال محتمل. افتحه من جهاز أو متصفح غير مستخدم للعمل أو البنوك، ولا تُدخل أي بيانات أو أرقام أو تُحمّل أي ملفات. قد تحجبه شبكة العمل، وقد يعرض صفحة فارغة لغير المستهدفين. البديل الآمن: سجل urlscan.",
      capturedShot: "لقطة الصفحة كما التقطها urlscan.io",
      src_urlscan: "بحث بالمحتوى (urlscan)",
      footnote: "يفتح الماسح الروابط في متصفح معزول على هذا الجهاز ويحفظ الالتقاطات على قرص SSD الخارجي، ولا يُدخل أي بيانات في المواقع. الوسم «غير مصرح به» يحتاج إشارتين مستقلتين على الأقل؛ وأي إجراء خارجي يتطلب موافقة بشرية.",
    },
    en: {
      title: "MoF Shield — Ministry of Finance", org: "Ministry of Finance", orgSub: "Arab Republic of Egypt", heading: "MoF Shield", subtitle: "Find sites and pages impersonating the Ministry, inspect them, and follow them until they close",
      navMonitor: "Media monitor", navMinister: "The Minister", navShield: "MoF Shield",
      vRegister: "Site register", vServers: "Suspicious servers", vCaptures: "Captures",
      capTitle: "All captures", capHint: "Every page our scanner opened — search by domain, IP, title, file name or sha256 fingerprint",
      capSearch: "Domain, IP, title, file name or sha256 fingerprint…", engine: "Engine", notInRegister: "Not in the Shield register",
      tRequests: "Requests", tFiles: "Files & fingerprints", tDomains: "Domains & servers", tRedirects: "Redirects",
      url: "URL", type: "Type", size: "Size", file: "File", hash: "Fingerprint", seenOn: "Seen on", otherSites: "other sites", httpStatus: "HTTP status",
      tlsIssuer: "Certificate issuer", tlsFrom: "Certificate issued", captures: "Earlier captures", har: "Download HAR", none: "No data.",
      sameKit: "same kit files", looksSame: "looks the same", sameIcon: "same icon", relHint: "Click any fingerprint or server to search every capture for it",
      exports: "Export", expBlock: "Blocklist (text)", expRpz: "RPZ file for ISPs",
      scan: "Scan now", scanning: "Scanning…",
      checkTitle: "Scan a link", checkHint: "Paste any suspicious link: our isolated scanner opens it as an Egyptian phone arriving from a Facebook ad, captures everything the page loads, then the Shield scores it and adds it to the register.", checkBtn: "Scan",
      checking: "Capturing and scoring… can take up to a minute",
      sites: "Site register", search: "Search domains and titles…",
      thDomain: "Site", thStatus: "Status", thScore: "Risk score", thSource: "Source", thCreated: "Created", thSeen: "First seen", thUp: "Up?", thReports: "Reports",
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
      key: { same_kit: "Same kit as a confirmed scam (from capture)", logo_or_design: "Uses Ministry logo or name", name_lookalike: "Domain resembles the Ministry", asks_sensitive: "Asks for card / OTP / transfer", scam_phrases: "Known scam wording", young_domain: "Recently registered domain", brand_mention: "Names the Ministry on the page", official: "On the official allowlist", gov_claim: "Claims to be an official government service", funnel_url: "Scam ad-funnel address (lander/preland)", security_blocked: "Already blocked as malicious", captured: "Content captured by urlscan", scanned: "Captured by MoF Scanner", news_site: "News outlet (not impersonation)", shared_server: "On a server hosting confirmed scam sites", kept: "Earlier evidence kept", rendered: "Script-built page (rendered in isolated browser)", other_country: "About another country" },
      empty: "No sites in this category.",
      daysOld: "days old", today: "today", unknownDate: "Unknown (registration record not available)",
      threats: "Threats", media: "News sites", linked: "Linked to scam server", server: "Server",
      serversTitle: "Suspicious servers", serversHint: "Servers hosting confirmed scam sites — everything on them is checked automatically",
      showSites: "Show its sites", srvDomains: "domains", firstSeen: "First seen",
      upNow: "Up now", downNow: "Down", takenDown: "Taken down",
      ourScan: "Capture (our own scanner)", scannedAt: "Scanned", server: "server", requestsN: "requests", domainsN: "domains",
      ourShot: "Page as captured by our scanner", redirects: "Redirect chain", contacted: "Domains the page contacted", fingerprint: "Page fingerprint",
      noScan: "Not captured by our scanner yet.", scanNow: "Scan now", lookyloo: "Independent Lookyloo capture",
      relatedTitle: "Related sites", samePage: "same page", sameServer: "same server",
      src_openphish: "OpenPhish", src_phishstats: "PhishStats", "src_same-server": "Same server (server sweep)", "src_name-family": "Name family (cert logs)",
      siteLink: "Site link", visit: "Open site", copyLink: "Copy link", urlscanRecord: "urlscan record (safe)",
      visitTip: "Opens the suspicious site in a new window — never enter any data",
      visitWarn: "Warning: likely scam site. Open it only on a device or browser you don't use for work or banking, and never type any data or download anything. Your work network may block it, and it may show a blank page to non-targets. Safe alternative: the urlscan record.",
      capturedShot: "Page as captured by urlscan.io",
      src_urlscan: "Content search (urlscan)",
      footnote: "The scanner opens links in an isolated browser on this Mac and stores captures on the external SSD; it never types data into a site. An “Unauthorized” label needs at least two independent signals; any external action requires human approval.",
    },
  };
  const COLOR = { media: "var(--muted)", linked: "#8e44ad", unauthorized: "var(--unauth)", review: "var(--review)", watch: "var(--watch)", official: "var(--official)", unreachable: "var(--down)", platform: "var(--down)" };

  const store = { get(k, d) { try { return localStorage.getItem(k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const qs = new URLSearchParams(location.search);
  const state = { lang: store.get("lang", "ar"), status: "threats", up: "", q: "", warning: {}, poll: null, open: null,
                  view: ["register", "servers", "captures"].includes(qs.get("view")) ? qs.get("view") : "register", cq: "", capTab: "requests", scanId: null };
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
  const ageDays = (iso) => (iso ? Math.floor((Date.now() - new Date(iso)) / 864e5) : null);
  const ageText = (iso) => { const d = ageDays(iso); if (d === null) return ""; return d < 1 ? t("today") : `${nf(d)} ${t("daysOld")}`; };
  const safeHref = (u) => (/^https?:\/\//i.test(u || "") ? u : null);
  const visitIcon = '<svg class="i" viewBox="0 0 24 24"><path d="M7 17L17 7M9 7h8v8"/></svg>';
  const pill = (s) => (s ? `<span class="pill st-${s}">${esc(t(s))}</span>` : `<span class="hint">${t("notInRegister")}</span>`);
  const size = (n) => (n == null ? "—" : n > 1048576 ? (n / 1048576).toFixed(1) + " MB" : n > 1024 ? Math.round(n / 1024) + " KB" : n + " B");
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
    const counts = { threats: (c.unauthorized || 0) + (c.review || 0), all: m.total - (c.official || 0) - (c.media || 0), ...c };
    $("#statusChips").innerHTML = ["threats", "unauthorized", "review", "linked", "watch", "unreachable", "media", "all"].map((st) =>
      `<button class="chip-btn ${state.status === st ? "on" : ""}" data-st="${st}" aria-pressed="${state.status === st}">${COLOR[st] ? `<i style="background:${COLOR[st]}"></i>` : ""}${t(st)} ${nf(counts[st] || 0)}</button>`).join("");
  }

  /* ---------------- table ---------------- */
  async function loadSites() {
    const p = new URLSearchParams(); p.set("status", state.status || "all"); if (state.status === "server") p.set("ip", state.ip || ""); if (state.q) p.set("q", state.q); if (state.up) p.set("up", state.up);
    const d = await api("/api/shield/sites?" + p);
    const uc = d.up_counts || {};
    $("#upChips").innerHTML = [["", t("all"), "", uc.all], ["up", t("upNow"), "var(--unauth)", uc.up], ["down", t("downNow"), "var(--down)", uc.down], ["taken", t("takenDown"), "var(--official)", uc.taken]]
      .map(([v, l, col, n]) => `<button class="chip-btn ${state.up === v ? "on" : ""}" data-up="${v}" aria-pressed="${state.up === v}">${col ? `<i style="background:${col}"></i>` : ""}${l} ${nf(n || 0)}</button>`).join("");
    $("#rows").innerHTML = d.sites.length ? d.sites.map((s) => `<tr data-d="${esc(s.domain)}">
      <td class="dom-cell"><span class="dom-line">${esc(s.domain)}${safeHref(s.url) ? `<a class="visit" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer" title="${esc(t("visitTip"))}" aria-label="${esc(t("visit"))}">${visitIcon}</a>` : ""}</span>${s.title ? `<small dir="auto">${esc(s.title)}</small>` : ""}</td>
      <td>${pill(s.status)}</td>
      <td><div class="scorebar"><div class="track"><div class="fill" style="width:${s.score}%;background:${COLOR[s.status] || "var(--watch)"}"></div></div><b>${nf(s.score)}</b></div></td>
      <td>${esc(t("src_" + s.source))}</td>
      <td class="created ${ageDays(s.created) !== null && ageDays(s.created) < 30 ? "young" : ""}" title="${esc(s.created ? date(s.created) : t("unknownDate"))}">${s.created ? `${new Date(s.created).toLocaleDateString(state.lang === "ar" ? "ar-EG" : "en-GB", { day: "numeric", month: "short", year: "numeric" })}<small>${ageText(s.created)}</small>` : "—"}</td>
      <td title="${esc(date(s.first_seen))}">${rel(s.first_seen)}</td>
      <td>${s.taken_down_at ? `<span class="updot"><i style="background:var(--official)"></i>${t("downTxt")}</span>` : s.is_up ? `<span class="updot"><i style="background:var(--unauth)"></i>${t("up")}</span>` : `<span class="updot"><i style="background:var(--down)"></i>${t("downTxt")}</span>`}</td>
      <td>${s.reports_sent ? nf(s.reports_sent) : "—"}</td></tr>`).join("")
      : `<tr><td colspan="8" class="empty">${t("empty")}</td></tr>`;
  }
  $("#rows").addEventListener("click", (e) => { if (e.target.closest("a")) return; const tr = e.target.closest("tr[data-d]"); if (tr) openSite(tr.dataset.d); });
  $("#upChips").addEventListener("click", (e) => { const b = e.target.closest(".chip-btn"); if (!b) return; state.up = b.dataset.up; loadSites(); });
  $("#statusChips").addEventListener("click", (e) => { const b = e.target.closest(".chip-btn"); if (!b) return; state.status = b.dataset.st; loadOverview(); loadSites(); });
  let deb; $("#q").addEventListener("input", (e) => { clearTimeout(deb); deb = setTimeout(() => { state.q = e.target.value.trim(); loadSites(); }, 250); });

  /* ---------------- views: register · servers · captures ---------------- */
  function setView(v, push = true) {
    state.view = v;
    document.querySelectorAll("section.view").forEach((el) => (el.hidden = el.dataset.view !== v));
    document.querySelectorAll("#viewSeg button").forEach((b) => { b.classList.toggle("on", b.dataset.view === v); b.setAttribute("aria-selected", b.dataset.view === v); });
    if (push) history.replaceState(null, "", v === "register" ? location.pathname : `?view=${v}`);
    if (v === "servers") loadServers();
    if (v === "captures") loadCaptures();
  }
  $("#viewSeg").addEventListener("click", (e) => { const b = e.target.closest("[data-view]"); if (b) setView(b.dataset.view); });

  /* ---------------- captures (our scanner) ---------------- */
  async function loadCaptures() {
    const d = await api("/api/scanner/search?limit=500&q=" + encodeURIComponent(state.cq));
    $("#crows").innerHTML = d.scans.length ? d.scans.map((s) => `<tr data-d="${esc(s.domain)}" data-scan="${esc(s.id)}">
      <td class="dom-cell"><span class="dom-line" dir="ltr">${esc(s.domain)}</span><small dir="ltr">${esc((s.final_url || s.url || "").replace(/^https?:\/\/[^/]+/, "").slice(0, 70))}</small></td>
      <td>${s.shield_status ? pill(s.shield_status) : "—"}</td>
      <td class="m">${esc(s.ip || "—")}</td><td dir="auto">${esc((s.title || "—").slice(0, 60))}</td>
      <td>${esc(s.engine || "—")}${s.ok ? "" : " ⚠"}</td><td title="${esc(date(s.scanned_at))}">${rel(s.scanned_at)}</td></tr>`).join("")
      : `<tr><td colspan="6" class="empty">${t("none")}</td></tr>`;
  }
  $("#crows").addEventListener("click", (e) => { const tr = e.target.closest("tr[data-scan]"); if (tr) openSite(tr.dataset.d, tr.dataset.scan); });
  let cdeb; $("#cq").addEventListener("input", (e) => { clearTimeout(cdeb); cdeb = setTimeout(() => { state.cq = e.target.value.trim(); loadCaptures(); }, 250); });
  function searchCaptures(q) { closeDrawer(); state.cq = q; $("#cq").value = q; setView("captures"); window.scrollTo({ top: $("#viewSeg").offsetTop - 80, behavior: "smooth" }); }

  /* ---------------- suspicious servers ---------------- */
  async function loadServers() {
    const d = await api("/api/shield/servers");
    if (!d.servers.length) { $("#servers").innerHTML = `<div class="card"><div class="empty">${t("empty")}</div></div>`; return; }
    $("#servers").innerHTML = d.servers.map((v) => `<div class="card server">
      <div class="srv-head"><div><div class="srv-ip" dir="ltr">${esc(v.ip)}</div>
        <div class="hint">${esc(v.asn || v.host_org || "—")}${v.country ? " · " + esc(v.country) : ""}</div></div>
        <button class="btn ghost small" data-ip="${esc(v.ip)}">${t("showSites")}</button></div>
      <div class="srv-stats">
        <span><b>${nf(v.domains)}</b>${t("srvDomains")}</span><span class="r"><b>${nf(v.unauthorized)}</b>${t("unauthorized")}</span>
        <span class="o"><b>${nf(v.review)}</b>${t("review")}</span><span class="p"><b>${nf(v.linked)}</b>${t("linked")}</span>
        <span><b>${nf(v.up)}</b>${t("upNow")}</span><span class="g"><b>${nf(v.taken)}</b>${t("takenDown")}</span></div>
      <div class="hint">${t("firstSeen")} ${rel(v.first_seen)}${v.host_abuse ? ` · ${t("hostAbuse")}: <span dir="ltr">${esc(v.host_abuse)}</span>` : ""}</div></div>`).join("");
  }
  $("#servers").addEventListener("click", (e) => {
    const b = e.target.closest("[data-ip]"); if (!b) return;
    state.status = "server"; state.ip = b.dataset.ip; state.up = "";
    setView("register"); loadSites(); $("#viewSeg").scrollIntoView({ behavior: "smooth", block: "start" });
  });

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
      loadOverview(); loadSites(); if (state.view === "captures") loadCaptures();
      if (r.status !== "platform" && r.domain) openSite(r.domain);
    } finally { $("#checkBtn").disabled = false; }
  });
  $("#checkResult").addEventListener("click", (e) => { const b = e.target.closest("[data-open]"); if (b) openSite(b.dataset.open); });

  /* ---------------- drawer ---------------- */
  async function openSite(domain, scanId) {
    if (state.open !== domain) state.capTab = "requests";
    state.open = domain; state.scanId = scanId || null;
    const [s, pkg] = await Promise.all([api(`/api/shield/site/${encodeURIComponent(domain)}${scanId ? `?scan=${encodeURIComponent(scanId)}` : ""}`),
      api(`/api/shield/site/${encodeURIComponent(domain)}/takedown`).catch(() => ({ channels: [] }))]);
    if (s.error) return toast(s.error);
    state.site = s;
    const ind = s.indicators || {};
    const sent = Object.fromEntries((s.reports_sent || []).map((r) => [r.channel, r.at]));
    const info = [["finalUrl", s.final_url || s.url], ["pageTitle", s.title], ["ip", s.ip], ["host", s.host_org], ["hostAbuse", s.host_abuse],
      ["registrar", s.registrar], ["regAbuse", s.registrar_abuse], ["created", s.created ? date(s.created) : null]];
    const flagged = ["unauthorized", "review"].includes(s.status);
    const inReg = s.in_register !== false;
    $("#drawerBody").innerHTML = `
      <div class="dr-head"><div><h3>${esc(s.domain)}</h3><div class="dr-score">${pill(s.status)}
        ${inReg ? `<span><b>${nf(s.score)}</b> <span class="hint">/ ${nf(100)}</span></span>` : ""}</div></div>
        <button class="x" id="closeDr" aria-label="Close"><svg class="i" viewBox="0 0 24 24"><path d="M6 6l12 12M18 6L6 18"/></svg></button></div>
      <div class="actions">${!inReg ? `<button class="btn primary small" data-act="deepscan">${t("scanNow")}</button>` : ""}
        ${inReg ? `<button class="btn ghost small" data-act="recheck">${t("recheck")}</button>` : ""}
        ${inReg && s.status !== "unauthorized" ? `<button class="btn danger small" data-act="unauthorized">${t("confirm")}</button>` : ""}
        ${inReg && s.status !== "watch" ? `<button class="btn ghost small" data-act="watch">${t("markWatch")}</button>` : ""}
        ${inReg && s.status !== "official" ? `<button class="btn ok small" data-act="official">${t("markOfficial")}</button>` : ""}
        ${inReg ? `<a class="btn ghost small" href="/api/shield/site/${encodeURIComponent(s.domain)}/evidence.zip">${t("evidence")}</a>` : ""}
      </div>
      ${safeHref(s.url) || ind.urlscan_result ? `<div class="dr-sec"><h4>${t("siteLink")}</h4><div class="visit-box">
        ${safeHref(s.url) ? `<div class="visit-url" dir="ltr">${esc(s.url)}</div>
        <div class="actions"><a class="btn danger small" href="${esc(s.url)}" target="_blank" rel="noopener noreferrer">${t("visit")} ${visitIcon}</a>
          <button class="btn ghost small" data-copyurl="${esc(s.url)}">${t("copyLink")}</button>
          ${safeHref(ind.urlscan_result) ? `<a class="btn ghost small" href="${esc(ind.urlscan_result)}" target="_blank" rel="noopener noreferrer">${t("urlscanRecord")}</a>` : ""}</div>` : ""}
        <div class="visit-warn">${t("visitWarn")}</div>
        ${safeHref(ind.screenshot) ? `<a class="shot" href="${esc(safeHref(ind.urlscan_result) || ind.screenshot)}" target="_blank" rel="noopener noreferrer"><img src="${esc(ind.screenshot)}" alt="${esc(t("capturedShot"))}" loading="lazy"><span>${t("capturedShot")}</span></a>` : ""}
      </div></div>` : ""}
      <div class="dr-sec"><h4>${t("ourScan")}</h4><div class="visit-box" id="capBox">${captureHtml(s, ind)}</div></div>
      ${(s.related || []).length ? `<div class="dr-sec"><h4>${t("relatedTitle")} (${nf(s.related.length)})</h4><div class="dr-list rel-list">${s.related.map((r) => `<button class="rel" data-rel="${esc(r.domain)}"><span dir="ltr">${esc(r.domain)}</span><span class="tags">${relTags(r)}${r.status ? pill(r.status) : ""}</span></button>`).join("")}</div></div>` : ""}
      ${inReg ? `<div class="dr-sec"><h4>${t("breakdown")}</h4><div class="dr-list">${(s.breakdown || []).map((b) => `<div class="bd-row"><span class="k">${esc(t("key")[b.key] || b.key)}</span>
        <span class="pts">${b.points ? "+" + nf(b.points) : "·"}</span><span class="ev">${esc(b.evidence)}</span></div>`).join("") || `<div class="hint" style="padding:10px 0">—</div>`}</div></div>
      <div class="dr-sec"><h4>${t("details")}</h4><dl class="info-grid dr-list">${info.map(([k, v]) => `<dt>${t(k)}</dt><dd>${esc(v || "—")}</dd>`).join("")}</dl></div>` : ""}
      ${(ind.phones || []).length + (ind.payment_links || []).length + (ind.emails || []).length ? `<div class="dr-sec"><h4>${t("indicators")}</h4><dl class="info-grid dr-list">
        ${ind.phones?.length ? `<dt>${t("phones")}</dt><dd>${ind.phones.map(esc).join("<br>")}</dd>` : ""}
        ${ind.payment_links?.length ? `<dt>${t("payLinks")}</dt><dd>${ind.payment_links.map(esc).join("<br>")}</dd>` : ""}
        ${ind.emails?.length ? `<dt>${t("emails")}</dt><dd>${ind.emails.map(esc).join("<br>")}</dd>` : ""}</dl></div>` : ""}
      ${flagged && pkg.channels ? `<div class="dr-sec"><h4>${t("takedown")}</h4><div class="note-box">${t("humanNote")}</div><div class="dr-list">
        ${pkg.channels.map((c) => `<div class="chan"><span>${esc(c.label)}${c.to ? `<br><small class="hint" dir="ltr">${esc(c.to)}</small>` : ""}</span>
          ${c.url ? `<a class="btn ghost small" href="${esc(c.url)}" target="_blank" rel="noopener">${t("openForm")}</a>` : c.type === "email" && c.to ? `<button class="btn ghost small" data-copy="email_${state.lang}">${t("copyEmail")}</button>` : "<span></span>"}
          ${sent[c.id] ? `<span class="sent">${t("sentAt")} ${rel(sent[c.id])}</span>` : `<button class="btn ghost small" data-sent="${c.id}">${t("markSent")}</button>`}</div>`).join("")}</div>
        <h4 style="margin-top:12px">${t("emailAr")}</h4><textarea class="email-box" dir="rtl" readonly>${esc(pkg.email_ar)}</textarea>
        <h4 style="margin-top:8px">${t("emailEn")}</h4><textarea class="email-box" dir="ltr" readonly>${esc(pkg.email_en)}</textarea></div>` : ""}
      ${inReg ? `<div class="dr-sec"><h4>${t("history")}</h4><ul class="ev-list dr-list">${(s.events || []).map((e) => `<li><b>${date(e.at)}</b>${esc(e.event)} — ${esc(e.detail)}</li>`).join("")}</ul></div>` : ""}`;
    $("#drawer").classList.add("open"); $("#scrim").classList.add("open");
    $("#drawerBody").dataset.pkg = JSON.stringify({ email_ar: pkg.email_ar, email_en: pkg.email_en });
  }
  const relTags = (r) => [r.same_kit && `<span class="tag kit">${t("sameKit")}</span>`, r.looks_same && `<span class="tag look">${t("looksSame")}</span>`,
    r.same_page && `<span class="tag">${t("samePage")}</span>`, r.same_ip && `<span class="tag">${t("sameServer")}</span>`, r.same_icon && `<span class="tag">${t("sameIcon")}</span>`].filter(Boolean).join("");

  function captureHtml(s, ind) {
    const c = s.scan;
    const tools = `<div class="actions"><button class="btn ghost small" data-act="deepscan">${t("scanNow")}</button>
      ${c && c.has_har ? `<a class="btn ghost small" href="/api/scanner/scan/${esc(c.id)}/har">${t("har")}</a>` : ""}
      ${safeHref(ind.lookyloo) ? `<a class="btn ghost small" href="${esc(ind.lookyloo)}" target="_blank" rel="noopener noreferrer">${t("lookyloo")}</a>` : ""}</div>`;
    if (!c) return `<div class="hint">${t("noScan")}</div>${tools}`;
    const tls = c.tls || {};
    const facts = [["server", c.ip, 1], ["httpStatus", c.status, 1], ["engine", c.engine], ["scannedAt", date(c.scanned_at)],
      ["requestsN", nf((c.requests || []).length)], ["domainsN", nf((c.domains || []).length)],
      ["tlsIssuer", tls.issuer], ["tlsFrom", tls.not_before ? date(tls.not_before) : null]].filter(([, v]) => v != null && v !== "");
    const tabs = [["requests", "tRequests", (c.requests || []).length], ["files", "tFiles", (c.resources || []).length],
      ["domains", "tDomains", (c.domains || []).length], ["redirects", "tRedirects", (c.redirects || []).length]];
    return `${c.has_screenshot ? `<a class="shot" href="/api/shield/scan/${esc(c.id)}/screenshot" target="_blank" rel="noopener"><img src="/api/shield/scan/${esc(c.id)}/screenshot" alt="${esc(t("ourShot"))}" loading="lazy"><span>${t("ourShot")}</span></a>` : ""}
      ${c.error ? `<div class="hint">${esc(c.error)}</div>` : ""}
      <div class="cap-facts">${facts.map(([k, v, mono]) => `<div><span>${t(k)}</span><b class="${mono ? "mono" : ""}">${mono ? `<button class="hashlink" data-q="${esc(v)}">${esc(v)}</button>` : esc(v)}</b></div>`).join("")}</div>
      ${(c.history || []).length > 1 ? `<div><div class="hint" style="margin-bottom:6px">${t("captures")}</div><div class="cap-hist">${c.history.map((h) => `<button data-scanid="${esc(h.id)}" class="${h.id === c.id ? "on" : ""}">${esc(new Date(h.scanned_at).toLocaleDateString(state.lang === "ar" ? "ar-EG" : "en-GB", { day: "numeric", month: "short" }))} · ${esc(h.engine || "")}${h.ok ? "" : " ⚠"}</button>`).join("")}</div></div>` : ""}
      <div class="cap-tabs" role="tablist">${tabs.map(([k, l, n]) => `<button data-captab="${k}" class="${state.capTab === k ? "on" : ""}">${t(l)} ${nf(n)}</button>`).join("")}</div>
      <div class="cap-panel">${capPanel(c)}</div>
      <div class="hint">${t("relHint")}</div>${tools}`;
  }

  function capPanel(c) {
    const none = `<div class="cap-empty">${t("none")}</div>`;
    if (state.capTab === "requests") return (c.requests || []).length ? `<table class="req"><thead><tr><th>${t("httpStatus")}</th><th>${t("type")}</th><th>${t("size")}</th><th>${t("server")}</th><th>${t("url")}</th></tr></thead><tbody>${
      c.requests.map((r) => `<tr><td class="m">${esc(r.status ?? "—")}</td><td class="m">${esc(r.type || "—")}</td><td class="m">${size(r.size)}</td><td class="m">${r.ip ? `<button class="hashlink" data-q="${esc(r.ip)}">${esc(r.ip)}</button>` : "—"}</td><td class="u">${esc(r.url)}</td></tr>`).join("")}</tbody></table>` : none;
    if (state.capTab === "files") return (c.resources || []).length ? `<table class="req"><thead><tr><th>${t("file")}</th><th>${t("size")}</th><th>${t("hash")}</th><th>${t("seenOn")}</th></tr></thead><tbody>${
      c.resources.map((r) => `<tr><td class="u" title="${esc(r.url)}">${esc(r.filename)}<br><small class="hint">${esc(r.mime || "")}</small></td><td class="m">${size(r.size)}</td>
        <td><button class="hashlink" data-q="${esc(r.sha256)}" title="${esc(r.sha256)}">${esc(r.sha256.slice(0, 16))}…</button></td>
        <td>${r.seen_elsewhere ? `<button class="hashlink seen" data-q="${esc(r.sha256)}">${nf(r.seen_elsewhere)} ${t("otherSites")}</button>` : "—"}</td></tr>`).join("")}</tbody></table>` : none;
    if (state.capTab === "domains") {
      const by = {}; (c.requests || []).forEach((r) => { try { const h = new URL(r.url).hostname; by[h] = by[h] || { n: 0, ips: new Set() }; by[h].n++; if (r.ip) by[h].ips.add(r.ip); } catch {} });
      const rows = Object.entries(by).sort((a, b) => b[1].n - a[1].n);
      return rows.length ? `<table class="req"><thead><tr><th>${t("thDomain")}</th><th>${t("requestsN")}</th><th>${t("server")}</th></tr></thead><tbody>${
        rows.map(([h, v]) => `<tr><td class="u"><button class="hashlink" data-q="${esc(h)}">${esc(h)}</button></td><td class="m">${nf(v.n)}</td><td class="m">${[...v.ips].map((ip) => `<button class="hashlink" data-q="${esc(ip)}">${esc(ip)}</button>`).join(" ")}</td></tr>`).join("")}</tbody></table>` : none;
    }
    return (c.redirects || []).length ? `<ol class="redir" dir="ltr" style="padding:10px 28px">${c.redirects.map((u) => `<li>${esc(u)}</li>`).join("")}</ol>` : none;
  }

  function closeDrawer() { $("#drawer").classList.remove("open"); $("#scrim").classList.remove("open"); state.open = null; }
  $("#scrim").addEventListener("click", closeDrawer);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") closeDrawer(); });
  $("#drawerBody").addEventListener("click", async (e) => {
    if (e.target.closest("#closeDr")) return closeDrawer();
    const ct = e.target.closest("[data-captab]")?.dataset.captab;
    if (ct) { state.capTab = ct; $("#capBox").innerHTML = captureHtml(state.site, state.site.indicators || {}); return; }
    const sid = e.target.closest("[data-scanid]")?.dataset.scanid;
    if (sid) return openSite(state.open, sid);
    const sq = e.target.closest("[data-q]")?.dataset.q;
    if (sq) return searchCaptures(sq);
    const d = state.open;
    const act = e.target.closest("[data-act]")?.dataset.act;
    const relD = e.target.closest("[data-rel]")?.dataset.rel;
    if (relD) return openSite(relD);
    if (act === "recheck") { e.target.disabled = true; await post(`/api/shield/site/${encodeURIComponent(d)}/recheck`); }
    else if (act === "deepscan") { const b = e.target.closest("button"); b.disabled = true; b.textContent = t("scanning"); await post(`/api/shield/site/${encodeURIComponent(d)}/deepscan`); state.scanId = null; }
    else if (act) { await post(`/api/shield/site/${encodeURIComponent(d)}/status`, { status: act }); }
    const sentCh = e.target.closest("[data-sent]")?.dataset.sent;
    if (sentCh) await post(`/api/shield/site/${encodeURIComponent(d)}/reported`, { channel: sentCh });
    const cu = e.target.closest("[data-copyurl]")?.dataset.copyurl;
    if (cu) return copy(cu);
    const cp = e.target.closest("[data-copy]")?.dataset.copy;
    if (cp) return copy(JSON.parse($("#drawerBody").dataset.pkg)[cp]);
    if (act || sentCh) { await openSite(d); loadOverview(); loadSites(); if (state.view === "captures") loadCaptures(); }
  });

  /* ---------------- top bar ---------------- */
  $("#scanBtn").addEventListener("click", async () => { await post("/api/shield/scan", { full: false }); loadOverview(); });
  $("#lang").addEventListener("click", () => { state.lang = state.lang === "ar" ? "en" : "ar"; store.set("lang", state.lang); applyLang(); loadOverview(); loadSites(); setView(state.view, false); if (state.open) openSite(state.open, state.scanId); });
  $("#theme").addEventListener("click", () => {
    const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = cur === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = next; store.set("theme", next);
  });
  $("#exportBtn").addEventListener("click", (e) => { e.stopPropagation(); $("#exportPop").hidden = !$("#exportPop").hidden; });
  document.addEventListener("click", () => ($("#exportPop").hidden = true));
  $("#copyWarn").addEventListener("click", () => copy(state.warning[state.lang] || ""));

  const th = store.get("theme", null); if (th) document.documentElement.dataset.theme = th;
  applyLang(); loadOverview(); loadSites(); setView(state.view, false);
  if (qs.get("scan")) api(`/api/scanner/scan/${encodeURIComponent(qs.get("scan"))}`).then((x) => x.domain && openSite(x.domain, x.id));
  setInterval(() => { if (!state.poll) { loadOverview(); loadSites(); } }, 60000);
})();
