/* The Minister — everything that mentions him, by tone */
(() => {
  const TONES = ["negative", "neutral", "positive"];
  const TC = { negative: "var(--neg)", neutral: "var(--neu)", positive: "var(--pos)" };
  const PC = { news: "var(--s-news)", youtube: "var(--s-youtube)", instagram: "var(--s-instagram)", facebook: "var(--s-facebook)", telegram: "var(--s-telegram)", x: "var(--s-x)", linkedin: "var(--s-linkedin)" };
  const T = {
    ar: {
      org: "وزارة المالية", orgSub: "جمهورية مصر العربية",
      navMonitor: "الرصد الإعلامي", navMinister: "الوزير", navShield: "درع المالية", navScanner: "الماسح",
      heading: (n) => `ما يُقال عن الوزير ${n}`,
      subtitle: "كل ما يذكر الوزير بالاسم أو الصفة في الأخبار ويوتيوب وتليجرام والتعليقات — مصنّف حسب الاتجاه",
      p1: "٢٤ ساعة", p7: "٧ أيام", p30: "٣٠ يوماً",
      toneTitle: "الاتجاه العام تجاه الوزير",
      vMostlyNeg: "يغلب عليه النقد", vMostlyPos: "يغلب عليه التأييد", vMixed: "متوازن", vNeutral: "يغلب عليه الطابع الإخباري المحايد", vNone: "لا توجد إشارات في هذه الفترة",
      trend: "الإشارات يومياً حسب الاتجاه", critical: "الأكثر انتقاداً", supportive: "الأكثر تأييداً",
      byOutlet: "الاتجاه حسب المصدر", byOutletHint: "أكثر ١٢ مصدراً ذكراً للوزير", topicsTitle: "الموضوعات المرتبطة بالوزير",
      voicesTitle: "شخصيات عامة تحدثت عنه", voicesHint: "من قائمة ميديا ٣٦٠ — اضغط لعرض ما قالوه",
      noVoices: "لم يذكره أحد من القائمة في هذه الفترة.",
      feed: "كل الإشارات", search: "بحث في النص والمصدر…", more: "عرض المزيد",
      all: "الكل", negative: "سلبي", neutral: "محايد", positive: "إيجابي",
      k_total: "إجمالي الإشارات", k_neg: "سلبية", k_pos: "إيجابية", k_neu: "محايدة", k_out: "مصادر مختلفة", k_reach: "مشاهدات وتفاعلات",
      ofTotal: "من الإجمالي", byName: "بالاسم", byTitle: "بالصفة", replies: "ردود",
      refAll: "كل أنواع الذكر", ref_name: "ذكر بالاسم", ref_title: "ذكر بالصفة (وزير المالية)", ref_reply: "تعليق على منشور يذكره",
      allPlatforms: "كل المنصات", news: "الأخبار", youtube: "يوتيوب", instagram: "إنستجرام", facebook: "فيسبوك", telegram: "تليجرام", x: "إكس", linkedin: "لينكدإن",
      sortNew: "الأحدث", sortEng: "الأعلى تفاعلاً", open: "فتح", items: "إشارة", noData: "لا توجد إشارات في هذه الفترة.",
      article: "مقال", video: "فيديو", comment: "تعليق", post: "منشور", message: "رسالة",
      topic: { tax: "الضرائب", customs: "الجمارك", debt: "الدين والقروض", budget: "الموازنة", wages: "الأجور والمعاشات", subsidies: "الدعم", prices: "التضخم والجنيه", imf: "صندوق النقد والتصنيف", assets: "بيع الأصول", investment: "الاستثمار والصادرات" },
      methodRules: "التصنيف الحالي آلي بالكلمات المفتاحية — يصبح أدق بكثير بعد إضافة مفتاح Claude (يقرأ اللهجة والسخرية والاتجاه تجاه الوزير تحديداً)",
      methodAI: "التصنيف بواسطة Claude: يقرأ الاتجاه تجاه الوزير تحديداً، مع اللهجة المصرية والسخرية",
      footnote: "يجمع النظام من مصادر عامة فقط ولا يخزن هويات أصحاب التعليقات. التصنيف مساعد لقرار المحلل وليس بديلاً عنه.",
    },
    en: {
      org: "Ministry of Finance", orgSub: "Arab Republic of Egypt",
      navMonitor: "Media monitor", navMinister: "The Minister", navShield: "MoF Shield", navScanner: "Scanner",
      heading: (n) => `What is said about Minister ${n}`,
      subtitle: "Everything that names the Minister or his title in news, YouTube, Telegram and comments — classified by tone",
      p1: "24 hours", p7: "7 days", p30: "30 days",
      toneTitle: "Overall tone toward the Minister",
      vMostlyNeg: "Mostly critical", vMostlyPos: "Mostly supportive", vMixed: "Mixed", vNeutral: "Mostly neutral news coverage", vNone: "No mentions in this period",
      trend: "Mentions per day by tone", critical: "Most critical", supportive: "Most supportive",
      byOutlet: "Tone by source", byOutletHint: "Top 12 sources mentioning him", topicsTitle: "Topics linked to the Minister",
      voicesTitle: "Public figures who spoke about him", voicesHint: "From the Media 360 list — click to see what they said",
      noVoices: "No one on the list mentioned him in this period.",
      feed: "All mentions", search: "Search text and source…", more: "Load more",
      all: "All", negative: "Negative", neutral: "Neutral", positive: "Positive",
      k_total: "Total mentions", k_neg: "Negative", k_pos: "Positive", k_neu: "Neutral", k_out: "Distinct sources", k_reach: "Views & interactions",
      ofTotal: "of total", byName: "by name", byTitle: "by title", replies: "replies",
      refAll: "All mention types", ref_name: "Named", ref_title: "By title (Finance Minister)", ref_reply: "Comment on a post about him",
      allPlatforms: "All platforms", news: "News", youtube: "YouTube", instagram: "Instagram", facebook: "Facebook", telegram: "Telegram", x: "X", linkedin: "LinkedIn",
      sortNew: "Newest", sortEng: "Most engaged", open: "Open", items: "mentions", noData: "No mentions in this period.",
      article: "Article", video: "Video", comment: "Comment", post: "Post", message: "Message",
      topic: { tax: "Taxes", customs: "Customs", debt: "Debt & loans", budget: "Budget", wages: "Wages & pensions", subsidies: "Subsidies", prices: "Inflation & pound", imf: "IMF & ratings", assets: "Asset sales", investment: "Investment & exports" },
      methodRules: "Tone is currently keyword-based — it becomes far more accurate once a Claude key is added (reads dialect, sarcasm and stance toward the Minister himself)",
      methodAI: "Tone by Claude: reads stance toward the Minister himself, Egyptian dialect and sarcasm",
      footnote: "Collected from public sources only; commenter identities are not stored. Classification supports, not replaces, analyst judgement.",
    },
  };

  const store = { get(k, d) { try { return localStorage.getItem(k) ?? d; } catch { return d; } }, set(k, v) { try { localStorage.setItem(k, v); } catch {} } };
  const state = { lang: store.get("lang", "ar"), days: +store.get("days", 7), tone: "", voice: "", page: 1, name: {} };
  const $ = (s) => document.querySelector(s);
  const t = (k) => T[state.lang][k] ?? k;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const loc = () => (state.lang === "ar" ? "ar-EG" : "en-US");
  const fmt = (n) => new Intl.NumberFormat(loc()).format(n || 0);
  const pct = (n) => new Intl.NumberFormat(loc(), { style: "percent", maximumFractionDigits: 0 }).format(n || 0);
  const compact = (n) => new Intl.NumberFormat(loc(), { notation: "compact" }).format(n || 0);
  function rel(iso) {
    if (!iso) return "";
    const d = new Date(iso), s = (Date.now() - d) / 1000, r = new Intl.RelativeTimeFormat(loc(), { numeric: "auto" });
    if (s < 3600) return r.format(-Math.max(1, Math.round(s / 60)), "minute");
    if (s < 86400) return r.format(-Math.round(s / 3600), "hour");
    if (s < 86400 * 7) return r.format(-Math.round(s / 86400), "day");
    return d.toLocaleDateString(loc(), { day: "numeric", month: "short" });
  }
  const tip = $("#tip");
  const showTip = (e, h) => { tip.innerHTML = h; tip.hidden = false; const r = tip.getBoundingClientRect(); let x = e.clientX + 14, y = e.clientY + 14; if (x + r.width > innerWidth - 8) x = e.clientX - r.width - 14; if (y + r.height > innerHeight - 8) y = e.clientY - r.height - 14; tip.style.left = x + "px"; tip.style.top = y + "px"; };
  const hideTip = () => (tip.hidden = true);
  const toneRows = (o) => TONES.map((k) => `<div class="row"><span><i style="background:${TC[k]}"></i>${t(k)}</span><span class="num">${fmt(o[k])}</span></div>`).join("");

  function applyLang() {
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach((el) => { const v = t(el.dataset.i18n); if (typeof v === "string") el.textContent = v; });
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => (el.placeholder = t(el.dataset.i18nPh)));
    $("#lang").textContent = state.lang === "ar" ? "EN" : "عربي";
    $("#heading").textContent = t("heading")(state.name[state.lang] || "");
    document.title = `${t("navMinister")} — ${t("org")}`;
    const opt = (sel, items) => { const cur = sel.value; sel.innerHTML = items.map(([v, l]) => `<option value="${v}">${esc(l)}</option>`).join(""); sel.value = cur || items[0][0]; };
    opt($("#fref"), [["", t("refAll")], ["name", t("ref_name")], ["title", t("ref_title")], ["reply", t("ref_reply")]]);
    opt($("#fplatform"), [["", t("allPlatforms")], ...["news", "youtube", "telegram", "instagram", "facebook", "x", "linkedin"].map((p) => [p, t(p)])]);
    opt($("#fsort"), [["", t("sortNew")], ["engagement", t("sortEng")]]);
    renderToneFilter();
  }

  function renderToneFilter() {
    $("#toneFilter").innerHTML = [["", t("all")], ...TONES.map((k) => [k, t(k)])].map(([v, l]) =>
      `<button class="sb ${v || "all"} ${state.tone === v ? "on" : ""}" data-tone="${v}" aria-pressed="${state.tone === v}">${v ? "<i></i>" : ""}${l}</button>`).join("");
  }

  /* ---------- overview ---------- */
  async function loadOverview() {
    const d = await (await fetch(`/api/minister?days=${state.days}`)).json();
    state.name = d.minister || {};
    $("#heading").textContent = t("heading")(state.name[state.lang] || "");
    $("#method").innerHTML = `<span class="src"><i class="sw" style="background:${d.ai_review ? "var(--green)" : "var(--neu)"}"></i>${esc(d.ai_review ? t("methodAI") : t("methodRules"))}</span>`;
    const tt = d.totals, total = tt.total || 0;
    const tone = { negative: tt.negative || 0, neutral: tt.neutral || 0, positive: tt.positive || 0 };
    // verdict
    let v = t("vNone"), cls = "";
    if (total) {
      const n = tone.negative / total, p = tone.positive / total;
      if (n >= 0.4 && n > p * 1.5) { v = t("vMostlyNeg"); cls = "neg"; }
      else if (p >= 0.4 && p > n * 1.5) { v = t("vMostlyPos"); cls = "pos"; }
      else if (n + p < 0.35) v = t("vNeutral");
      else v = t("vMixed");
    }
    $("#verdict").innerHTML = `<span class="${cls}">${esc(v)}</span>`;
    $("#toneLegend").innerHTML = TONES.map((k) => `<span><i style="background:${TC[k]}"></i>${t(k)} <b>${total ? pct(tone[k] / total) : "—"}</b></span>`).join("");
    $("#toneBar").innerHTML = total ? TONES.filter((k) => tone[k]).map((k) => `<i class="${k.slice(0, 3)}" style="flex-grow:${tone[k]}" data-k="${k}"></i>`).join("") : "";
    $("#toneBar").setAttribute("aria-label", TONES.map((k) => `${t(k)} ${fmt(tone[k])}`).join("، "));
    $("#toneBar").querySelectorAll("i").forEach((el) => {
      el.addEventListener("mousemove", (e) => showTip(e, `<b>${t(el.dataset.k)}</b><div class="row"><span>${fmt(tone[el.dataset.k])} ${t("items")}</span><span class="num">${pct(tone[el.dataset.k] / total)}</span></div>`));
      el.addEventListener("mouseleave", hideTip);
    });
    // kpis
    const cards = [
      ["k_total", fmt(total), `${fmt(tt.by_name)} ${t("byName")} · ${fmt(tt.by_title)} ${t("byTitle")} · ${fmt(tt.replies)} ${t("replies")}`, ""],
      ["k_neg", fmt(tone.negative), total ? `${pct(tone.negative / total)} ${t("ofTotal")}` : "", "neg"],
      ["k_pos", fmt(tone.positive), total ? `${pct(tone.positive / total)} ${t("ofTotal")}` : "", "pos"],
      ["k_neu", fmt(tone.neutral), total ? `${pct(tone.neutral / total)} ${t("ofTotal")}` : "", ""],
      ["k_out", fmt(tt.outlets), "", ""],
      ["k_reach", compact((tt.views || 0) + (tt.engagement || 0)), "", ""],
    ];
    $("#kpis").innerHTML = cards.map(([k, val, sub, c]) => `<div class="kpi ${c}"><div class="lbl">${t(k)}</div><div class="val">${val}</div><div class="sub">${esc(sub)}</div></div>`).join("");
    trend(d.timeline);
    quotes("#topNeg", d.top_negative);
    quotes("#topPos", d.top_positive);
    rows("#outlets", d.by_source.map((r) => ({ label: r.source, n: r.n, neg: r.neg, pos: r.pos })));
    rows("#topics", d.topics.map((r) => ({ label: t("topic")[r.topic] || r.topic, n: r.n, neg: r.neg, pos: r.pos })));
    voices(d.voices);
  }

  function trend(data) {
    const el = $("#trend"), days = [], n = Math.max(state.days, 1), rtl = state.lang === "ar";
    for (let i = n - 1; i >= 0; i--) days.push(new Date(Date.now() - i * 864e5).toISOString().slice(0, 10));
    const by = Object.fromEntries(days.map((d) => [d, { negative: 0, neutral: 0, positive: 0 }]));
    data.forEach((r) => { if (by[r.day] && r.tone in by[r.day]) by[r.day][r.tone] = r.n; });
    const tot = days.map((d) => TONES.reduce((s, k) => s + by[d][k], 0)), max = Math.max(4, ...tot);
    const W = 1000, H = 200, padL = 34, padB = 24, padT = 8, iw = W - padL - 8, ih = H - padB - padT, step = iw / days.length, bw = Math.min(40, step * 0.6);
    const raw = max / 4, mag = 10 ** Math.floor(Math.log10(raw)), f = raw / mag, st = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * mag;
    const ticks = []; for (let v = 0; v <= max + st * 0.999; v += st) ticks.push(Math.round(v)); const top = ticks.at(-1);
    const X = (i) => (rtl ? W - 8 - (i + 0.5) * step : padL + (i + 0.5) * step), Y = (v) => padT + ih - (v / top) * ih;
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t("trend"))}"><g class="grid">`;
    ticks.forEach((v) => (s += `<line x1="${rtl ? 8 : padL}" x2="${rtl ? W - padL : W - 8}" y1="${Y(v)}" y2="${Y(v)}"/>`));
    s += `</g><g class="axis">` + ticks.map((v) => `<text x="${rtl ? W - padL + 6 : padL - 6}" y="${Y(v) + 4}" text-anchor="${rtl ? "start" : "end"}">${compact(v)}</text>`).join("") + `</g>`;
    const every = Math.ceil(days.length / 10);
    days.forEach((d, i) => {
      let y = padT + ih; const segs = TONES.filter((k) => by[d][k]);
      s += `<g class="col" data-i="${i}">`;
      segs.forEach((k, j) => {
        const h = (by[d][k] / top) * ih; y -= h; const last = j === segs.length - 1, gap = last ? 0 : 2;
        s += last ? `<path d="M${X(i) - bw / 2},${y + h}V${y + Math.min(4, h)}Q${X(i) - bw / 2},${y} ${X(i) - bw / 2 + Math.min(4, bw / 2)},${y}H${X(i) + bw / 2 - Math.min(4, bw / 2)}Q${X(i) + bw / 2},${y} ${X(i) + bw / 2},${y + Math.min(4, h)}V${y + h}Z" fill="${TC[k]}"/>`
          : `<rect x="${X(i) - bw / 2}" y="${y + gap}" width="${bw}" height="${Math.max(h - gap, 0.5)}" fill="${TC[k]}"/>`;
      });
      s += `<rect class="hit" x="${X(i) - step / 2}" y="${padT}" width="${step}" height="${ih}"/></g>`;
      if (i % every === 0 || i === days.length - 1) s += `<text x="${X(i)}" y="${H - 6}" text-anchor="middle" style="fill:var(--muted);font-size:11px">${new Date(d).toLocaleDateString(loc(), { day: "numeric", month: "short" })}</text>`;
    });
    s += `<line class="baseline" x1="${rtl ? 8 : padL}" x2="${rtl ? W - padL : W - 8}" y1="${padT + ih}" y2="${padT + ih}"/></svg>`;
    el.innerHTML = s;
    el.querySelectorAll(".col").forEach((g) => {
      const d = days[+g.dataset.i];
      g.addEventListener("mousemove", (e) => showTip(e, `<b>${new Date(d).toLocaleDateString(loc(), { weekday: "short", day: "numeric", month: "short" })}</b>${toneRows(by[d])}`));
      g.addEventListener("mouseleave", hideTip);
    });
    $("#trendLegend").innerHTML = TONES.map((k) => `<span><i style="background:${TC[k]}"></i>${t(k)}</span>`).join("");
  }

  function quotes(sel, list) {
    $(sel).innerHTML = list.length ? list.map((r) => `<li>
      <div class="q" dir="auto">${esc(r.title || r.text)}</div>
      <div class="meta"><i class="sw" style="width:7px;height:7px;border-radius:50%;display:inline-block;background:${PC[r.platform]}"></i>${t(r.platform)} · ${t(r.kind)}${r.source_name ? ` · <span dir="auto">${esc(r.source_name)}</span>` : ""} · ${rel(r.published_at || r.collected_at)}
        <a href="${esc(r.url)}" target="_blank" rel="noopener">${t("open")}</a></div></li>`).join("")
      : `<li class="empty">${t("noData")}</li>`;
  }

  function rows(sel, list) {
    if (!list.length) { $(sel).innerHTML = `<div class="empty">${t("noData")}</div>`; return; }
    const max = Math.max(...list.map((r) => r.n));
    $(sel).innerHTML = list.map((r, i) => {
      const neu = r.n - r.neg - r.pos;
      return `<div class="orow" data-i="${i}"><span class="name" dir="auto">${esc(r.label)}</span>
        <span class="bar" style="width:${(r.n / max) * 100}%">${r.neg ? `<i style="flex:${r.neg};background:var(--neg)"></i>` : ""}${neu ? `<i style="flex:${neu};background:var(--neu)"></i>` : ""}${r.pos ? `<i style="flex:${r.pos};background:var(--pos)"></i>` : ""}</span>
        <span class="n">${fmt(r.n)}</span></div>`;
    }).join("");
    $(sel).querySelectorAll(".orow").forEach((el) => {
      const r = list[+el.dataset.i];
      el.addEventListener("mousemove", (e) => showTip(e, `<b dir="auto">${esc(r.label)}</b>${toneRows({ negative: r.neg, neutral: r.n - r.neg - r.pos, positive: r.pos })}`));
      el.addEventListener("mouseleave", hideTip);
    });
  }

  function voices(list) {
    $("#voices").innerHTML = list.length ? list.map((v) => `<button class="voice ${state.voice === v.name ? "on" : ""}" data-v="${esc(v.name)}">
      <b dir="auto">${esc(v.name)}</b><span>${fmt(v.n)} ${t("items")} · ${t("negative")} ${fmt(v.neg)} · ${t("positive")} ${fmt(v.pos)}</span></button>`).join("")
      : `<div class="empty" style="width:100%">${t("noVoices")}</div>`;
  }
  $("#voices").addEventListener("click", (e) => {
    const b = e.target.closest(".voice"); if (!b) return;
    state.voice = state.voice === b.dataset.v ? "" : b.dataset.v;
    document.querySelectorAll(".voice").forEach((x) => x.classList.toggle("on", x.dataset.v === state.voice));
    resetFeed(); $("#feedCard").scrollIntoView({ behavior: "smooth" });
  });

  /* ---------- feed ---------- */
  function query() {
    const p = new URLSearchParams({ days: state.days, page: state.page, size: 30 });
    if (state.tone) p.set("tone", state.tone);
    if (state.voice) p.set("voice", state.voice);
    if ($("#fq").value) p.set("q", $("#fq").value);
    if ($("#fref").value) p.set("ref", $("#fref").value);
    if ($("#fplatform").value) p.set("platform", $("#fplatform").value);
    if ($("#fsort").value) p.set("sort", $("#fsort").value);
    return p;
  }
  function resetFeed() { state.page = 1; loadFeed(false); }
  async function loadFeed(append) {
    const d = await (await fetch("/api/minister/items?" + query())).json();
    $("#feedCount").textContent = `${fmt(d.total)} ${t("items")}`;
    const html = d.items.map((r) => `<article class="item">
      <div style="min-width:0">
        <div class="head"><i class="pdot" style="background:${PC[r.platform]}"></i><span class="plat">${t(r.platform)}</span>·<span>${t(r.kind)}</span>${r.source_name ? `·<span class="src-name" dir="auto">${esc(r.source_name)}</span>` : ""}·<span>${rel(r.published_at || r.collected_at)}</span>
          <span class="ref">${t("ref_" + r.minister_ref)}</span></div>
        ${r.title ? `<div class="title" dir="auto">${esc(r.title)}</div>` : ""}${r.text ? `<div class="text" dir="auto">${esc(r.text)}</div>` : ""}
        <div class="foot-row"><span class="sent ${r.tone}">${t(r.tone)}</span>
          ${(r.voices || []).map((v) => `<span class="voice-tag" dir="auto">${esc(v)}</span>`).join("")}</div>
      </div>
      <div class="side"><a class="icon-btn" href="${esc(r.url)}" target="_blank" rel="noopener" aria-label="${t("open")}" title="${t("open")}"><svg class="i" viewBox="0 0 24 24"><path d="M7 17L17 7M9 7h8v8"/></svg></a></div></article>`).join("");
    if (append) $("#feed").insertAdjacentHTML("beforeend", html);
    else $("#feed").innerHTML = html || `<div class="empty">${t("noData")}</div>`;
    $("#more").hidden = d.page * d.size >= d.total;
  }
  $("#feed").addEventListener("click", (e) => { const x = e.target.closest(".text"); if (x) x.classList.toggle("open"); });
  $("#toneFilter").addEventListener("click", (e) => { const b = e.target.closest(".sb"); if (!b) return; state.tone = b.dataset.tone; renderToneFilter(); resetFeed(); });
  let deb; $("#fq").addEventListener("input", () => { clearTimeout(deb); deb = setTimeout(resetFeed, 300); });
  ["#fref", "#fplatform", "#fsort"].forEach((s) => $(s).addEventListener("change", resetFeed));
  $("#more").addEventListener("click", () => { state.page++; loadFeed(true); });

  /* ---------- top bar ---------- */
  document.querySelectorAll("#period button").forEach((b) => b.addEventListener("click", () => {
    state.days = +b.dataset.days; store.set("days", state.days);
    document.querySelectorAll("#period button").forEach((x) => x.classList.toggle("on", x === b));
    loadOverview(); resetFeed();
  }));
  $("#lang").addEventListener("click", () => { state.lang = state.lang === "ar" ? "en" : "ar"; store.set("lang", state.lang); applyLang(); loadOverview(); resetFeed(); });
  $("#theme").addEventListener("click", () => {
    const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = cur === "dark" ? "light" : "dark"; document.documentElement.dataset.theme = next; store.set("theme", next);
  });

  const th = store.get("theme", null); if (th) document.documentElement.dataset.theme = th;
  document.querySelectorAll("#period button").forEach((x) => x.classList.toggle("on", +x.dataset.days === state.days));
  applyLang(); loadOverview(); loadFeed(false);
  setInterval(loadOverview, 120000);
})();
