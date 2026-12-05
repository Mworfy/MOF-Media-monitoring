/* MoF Media Monitor — dashboard */
(() => {
  const PLATFORMS = ["news", "youtube", "instagram", "facebook", "telegram", "x", "linkedin"]; // fixed colour order
  const T = {
    ar: {
      title: "الرصد الإعلامي — وزارة المالية", org: "وزارة المالية", orgSub: "جمهورية مصر العربية", heading: "الرصد الإعلامي والرأي العام", subtitle: "ما يُنشر ويُقال عن الوزارة والمالية العامة — من مصادر عامة ورسمية فقط",
      p1: "٢٤ ساعة", p7: "٧ أيام", p30: "٣٠ يوماً", run: "تحديث الآن", running: "جارٍ الجمع…",
      export: "تصدير", exportCsv: "Excel / CSV", exportJson: "JSON (للوكيل الذكي)",
      volume: "حجم التداول حسب المنصة", topics: "الموضوعات واتجاه التفاعل", stories: "أكثر الأخبار تداولاً",
      storiesHint: "عدد المنافذ التي نشرت الخبر", engaged: "الأعلى تفاعلاً", feed: "كل ما تم رصده",
      search: "بحث في النصوص والمصادر…", flaggedOnly: "المعلّمة فقط", more: "عرض المزيد",
      aiReview: "المراجعة الذكية", aiOn: "تعمل", aiOff: "تحتاج مفتاح Claude", aiHint: "يراجع Claude كل عنصر جديد: هل يخص مصر والمالية العامة فعلاً، وما اتجاه التعليق",
      navMonitor: "الرصد الإعلامي", navMinister: "الوزير", navShield: "درع المالية", navScanner: "الماسح",
      intlTitle: "الإعلام الدولي عن مصر", intlHint: "ما تنشره وسائل الإعلام الأجنبية والعربية الدولية (CNN، رويترز، بلومبرغ، BBC، الشرق الأوسط…) عن اقتصاد مصر ومالياتها", intlAll: "عرض الكل", allOrigins: "محلي ودولي", local: "إعلام محلي", international: "إعلام دولي", lang_en: "إنجليزي", lang_ar: "عربي",
      sentFilter: "اتجاه التفاعل:", all: "الكل", allPlatforms: "كل المنصات", allTopics: "كل الموضوعات", allSent: "كل الاتجاهات", allKinds: "كل الأنواع",
      sortNew: "الأحدث", sortEng: "الأعلى تفاعلاً",
      k_total: "إجمالي الرصد", k_24: "آخر ٢٤ ساعة", k_social: "تفاعلات اجتماعية", k_neg: "نسبة السلبي", k_src: "مصادر مختلفة",
      k_total_sub: "مقالات ومنشورات وتعليقات", k_24_sub: "عنصر جديد", k_social_sub: "تعليقات ومنشورات ورسائل", k_neg_sub: "من العناصر المصنّفة", k_src_sub: "منافذ وقنوات وصفحات",
      negative: "سلبي", neutral: "محايد", positive: "إيجابي",
      news: "الأخبار", youtube: "يوتيوب", instagram: "إنستجرام", facebook: "فيسبوك", telegram: "تليجرام", x: "إكس (تويتر)", linkedin: "لينكدإن",
      article: "مقال", video: "فيديو", comment: "تعليق", post: "منشور", message: "رسالة",
      ok: "يعمل", error: "خطأ", skipped: "غير مُعد", never: "لم يُشغّل", notConfigured: "يحتاج إعداد",
      items: "عنصر", outlets: "منفذ", open: "فتح", flag: "تعليم للمتابعة", noData: "لا توجد بيانات بعد — اضغط «تحديث الآن» لبدء الجمع.", noMatch: "لا توجد عناصر تطابق الفلاتر المختارة في هذه الفترة.", activeFilters: "الفلاتر المفعّلة", clearFilters: "مسح الفلاتر", widen: "توسيع الفترة إلى ٣٠ يوماً",
      footnote: "يجمع هذا النظام من مصادر عامة متاحة رسمياً فقط (أخبار جوجل، واجهات يوتيوب وميتا وتليجرام الرسمية). لا تُخزَّن هويات أصحاب التعليقات. تصنيف الاتجاه مؤشّر آلي بالكلمات المفتاحية ويحتاج مراجعة المحلل.",
      reportTitle: "التقرير اليومي لصوت المواطن", reportOpen: "فتح التقرير", reportGen: "إنشاء تقرير اليوم", reportBusy: "جارٍ إعداد التقرير…",
      reportAuto: (t) => `يُنشأ تلقائياً كل يوم الساعة ${t} بتوقيت القاهرة: ماذا قال الناس، الشكاوى المتكررة، والإجراءات المقترحة.`,
      reportNone: "لا توجد تقارير بعد",
      showMore: "المزيد", showLess: "أقل", ago: "منذ", likes: "إعجاب", cmts: "تعليق", shares: "مشاركة", views: "مشاهدة",
    },
    en: {
      title: "Media Monitor — Ministry of Finance", org: "Ministry of Finance", orgSub: "Arab Republic of Egypt", heading: "Media & public opinion", subtitle: "What is published and said about the Ministry and public finance — public, official sources only",
      p1: "24 hours", p7: "7 days", p30: "30 days", run: "Run now", running: "Collecting…",
      export: "Export", exportCsv: "Excel / CSV", exportJson: "JSON (for AI agent)",
      volume: "Volume by platform", topics: "Topics & reaction", stories: "Most-covered stories",
      storiesHint: "Number of outlets carrying the story", engaged: "Most engaged", feed: "Everything collected",
      search: "Search text and sources…", flaggedOnly: "Flagged only", more: "Load more",
      aiReview: "AI review", aiOn: "on", aiOff: "needs Claude key", aiHint: "Claude checks every new item: is it really about Egypt and public finance, and what is its sentiment",
      navMonitor: "Media monitor", navMinister: "The Minister", navShield: "MoF Shield", navScanner: "Scanner",
      intlTitle: "Foreign media on Egypt", intlHint: "What foreign and pan-Arab outlets (CNN, Reuters, Bloomberg, BBC, Asharq Al-Awsat…) publish about Egypt's economy and finances", intlAll: "View all", allOrigins: "Local & foreign", local: "Local media", international: "Foreign media", lang_en: "EN", lang_ar: "AR",
      sentFilter: "Sentiment:", all: "All", allPlatforms: "All platforms", allTopics: "All topics", allSent: "All sentiment", allKinds: "All types",
      sortNew: "Newest", sortEng: "Most engaged",
      k_total: "Total mentions", k_24: "Last 24 hours", k_social: "Social reactions", k_neg: "Negative share", k_src: "Distinct sources",
      k_total_sub: "articles, posts, comments", k_24_sub: "new items", k_social_sub: "comments, posts, messages", k_neg_sub: "of classified items", k_src_sub: "outlets, channels, pages",
      negative: "Negative", neutral: "Neutral", positive: "Positive",
      news: "News", youtube: "YouTube", instagram: "Instagram", facebook: "Facebook", telegram: "Telegram", x: "X (Twitter)", linkedin: "LinkedIn",
      article: "Article", video: "Video", comment: "Comment", post: "Post", message: "Message",
      ok: "OK", error: "Error", skipped: "Not set up", never: "Not run", notConfigured: "Needs setup",
      items: "items", outlets: "outlets", open: "Open", flag: "Flag for follow-up", noData: "No data yet — press “Run now” to start collecting.", noMatch: "Nothing matches the selected filters in this period.", activeFilters: "Active filters", clearFilters: "Clear filters", widen: "Widen to 30 days",
      footnote: "Collects only from publicly, officially accessible sources (Google News, official YouTube, Meta and Telegram APIs). Commenter identities are not stored. Sentiment is an automatic keyword indicator and needs analyst review.",
      reportTitle: "Daily Citizen Voice report", reportOpen: "Open report", reportGen: "Generate today's report", reportBusy: "Preparing report…",
      reportAuto: (t) => `Created automatically every day at ${t} Cairo time: what people said, recurring complaints, and recommended actions.`,
      reportNone: "No reports yet",
      showMore: "More", showLess: "Less", ago: "ago", likes: "likes", cmts: "comments", shares: "shares", views: "views",
    },
  };
  const SENT_ICON = { negative: "▼", neutral: "●", positive: "▲" };

  const store = {
    get(k, d) { try { return localStorage.getItem(k) ?? d; } catch { return d; } },
    set(k, v) { try { localStorage.setItem(k, v); } catch {} },
  };
  const state = { lang: store.get("lang", "ar"), days: +store.get("days", 7), sent: "", page: 1, topics: {}, polling: null };
  const $ = (s) => document.querySelector(s);
  const t = (k) => T[state.lang][k] ?? k;
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const nf = () => new Intl.NumberFormat(state.lang === "ar" ? "ar-EG" : "en-US");
  const fmt = (n) => (n == null ? "—" : nf().format(n));
  const compact = (n) => new Intl.NumberFormat(state.lang === "ar" ? "ar-EG" : "en-US", { notation: "compact" }).format(n || 0);
  const topicLabel = (k) => state.topics[k]?.[state.lang] || k;
  const color = (p) => `var(--s-${p})`;

  function rel(iso) {
    if (!iso) return "";
    const d = new Date(iso), diff = (Date.now() - d) / 1000;
    const rtf = new Intl.RelativeTimeFormat(state.lang === "ar" ? "ar-EG" : "en", { numeric: "auto" });
    if (diff < 3600) return rtf.format(-Math.max(1, Math.round(diff / 60)), "minute");
    if (diff < 86400) return rtf.format(-Math.round(diff / 3600), "hour");
    if (diff < 86400 * 7) return rtf.format(-Math.round(diff / 86400), "day");
    return d.toLocaleDateString(state.lang === "ar" ? "ar-EG" : "en-GB", { day: "numeric", month: "short" });
  }

  /* ---------------- i18n ---------------- */
  function applyLang() {
    document.documentElement.lang = state.lang;
    document.documentElement.dir = state.lang === "ar" ? "rtl" : "ltr";
    document.querySelectorAll("[data-i18n]").forEach((el) => (el.textContent = t(el.dataset.i18n)));
    document.querySelectorAll("[data-i18n-ph]").forEach((el) => (el.placeholder = t(el.dataset.i18nPh)));
    $("#lang").textContent = state.lang === "ar" ? "EN" : "عربي";
    document.title = t("title");
    buildFilters();
  }

  function opt(sel, items, keep) {
    const cur = keep ?? sel.value;
    sel.innerHTML = items.map(([v, l]) => `<option value="${esc(v)}">${esc(l)}</option>`).join("");
    sel.value = cur || items[0][0];
  }
  function buildFilters() {
    opt($("#fplatform"), [["", t("allPlatforms")], ...PLATFORMS.map((p) => [p, t(p)])]);
    opt($("#ftopic"), [["", t("allTopics")], ...Object.keys(state.topics).map((k) => [k, topicLabel(k)])]);
    opt($("#forigin"), [["", t("allOrigins")], ["local", t("local")], ["international", t("international")]]);
    opt($("#fkind"), [["", t("allKinds")], ...["article", "video", "post", "comment", "message"].map((k) => [k, t(k)])]);
    opt($("#fsort"), [["", t("sortNew")], ["engagement", t("sortEng")]]);
  }

  /* ---------------- tooltip ---------------- */
  const tip = $("#tip");
  function showTip(e, html) {
    tip.innerHTML = html; tip.hidden = false;
    const r = tip.getBoundingClientRect();
    let x = e.clientX + 14, y = e.clientY + 14;
    if (x + r.width > innerWidth - 8) x = e.clientX - r.width - 14;
    if (y + r.height > innerHeight - 8) y = e.clientY - r.height - 14;
    tip.style.left = x + "px"; tip.style.top = y + "px";
  }
  const hideTip = () => (tip.hidden = true);

  /* ---------------- charts ---------------- */
  function timeline(data) {
    const el = $("#timeline");
    const days = [];
    const n = Math.max(state.days, 1);
    for (let i = n - 1; i >= 0; i--) days.push(new Date(Date.now() - i * 864e5).toISOString().slice(0, 10));
    const by = Object.fromEntries(days.map((d) => [d, Object.fromEntries(PLATFORMS.map((p) => [p, 0]))]));
    data.forEach((r) => { if (by[r.day]) by[r.day][r.platform] = r.n; });
    const totals = days.map((d) => PLATFORMS.reduce((s, p) => s + by[d][p], 0));
    const max = Math.max(4, ...totals);
    const W = 1000, H = 230, padL = 36, padB = 26, padT = 8, iw = W - padL - 8, ih = H - padB - padT;
    const step = iw / days.length, bw = Math.min(46, step * 0.62);
    const ticks = niceTicks(max);
    const rtl = state.lang === "ar";
    const X = (i) => (rtl ? W - 8 - (i + 0.5) * step : padL + (i + 0.5) * step);
    let s = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(t("volume"))}">`;
    s += `<g class="grid">${ticks.map((v) => { const y = padT + ih - (v / ticks.at(-1)) * ih; return `<line x1="${rtl ? 8 : padL}" x2="${rtl ? W - padL : W - 8}" y1="${y}" y2="${y}"/>`; }).join("")}</g>`;
    s += `<g class="axis">${ticks.map((v) => { const y = padT + ih - (v / ticks.at(-1)) * ih; return `<text x="${rtl ? W - padL + 6 : padL - 6}" y="${y + 4}" text-anchor="${rtl ? "start" : "end"}">${compact(v)}</text>`; }).join("")}</g>`;
    const top = ticks.at(-1);
    const labelEvery = Math.ceil(days.length / 10);
    days.forEach((d, i) => {
      let y = padT + ih;
      const segs = PLATFORMS.filter((p) => by[d][p] > 0);
      s += `<g class="col" data-i="${i}">`;
      segs.forEach((p, j) => {
        const h = (by[d][p] / top) * ih;
        const gap = j < segs.length - 1 ? 2 : 0;
        y -= h;
        const isTop = j === segs.length - 1;
        s += isTop
          ? `<path d="${roundTop(X(i) - bw / 2, y, bw, Math.max(h - 0, 1), 4)}" fill="${color(p)}"/>`
          : `<rect x="${X(i) - bw / 2}" y="${y + gap}" width="${bw}" height="${Math.max(h - gap, 0.5)}" fill="${color(p)}"/>`;
      });
      s += `<rect class="hit" x="${X(i) - step / 2}" y="${padT}" width="${step}" height="${ih}"/></g>`;
      if (i % labelEvery === 0 || i === days.length - 1)
        s += `<text class="axis" x="${X(i)}" y="${H - 6}" text-anchor="middle" style="fill:var(--muted);font-size:11px">${new Date(d).toLocaleDateString(rtl ? "ar-EG" : "en-GB", { day: "numeric", month: "short" })}</text>`;
    });
    s += `<line class="baseline" x1="${rtl ? 8 : padL}" x2="${rtl ? W - padL : W - 8}" y1="${padT + ih}" y2="${padT + ih}"/></svg>`;
    el.innerHTML = s;
    el.querySelectorAll(".col").forEach((g) => {
      const i = +g.dataset.i, d = days[i];
      g.addEventListener("mousemove", (e) => showTip(e,
        `<b>${new Date(d).toLocaleDateString(rtl ? "ar-EG" : "en-GB", { weekday: "short", day: "numeric", month: "short" })}</b>` +
        PLATFORMS.filter((p) => by[d][p]).map((p) => `<div class="row"><span><i style="background:${color(p)}"></i>${t(p)}</span><span class="num">${fmt(by[d][p])}</span></div>`).join("") +
        `<div class="row" style="margin-top:4px;border-top:1px solid var(--line);padding-top:4px"><span>${t("all")}</span><span class="num">${fmt(totals[i])}</span></div>`));
      g.addEventListener("mouseleave", hideTip);
    });
    const present = PLATFORMS.filter((p) => data.some((r) => r.platform === p));
    $("#tlLegend").innerHTML = (present.length ? present : PLATFORMS).map((p) => `<span><i style="background:${color(p)}"></i>${t(p)}</span>`).join("");
  }

  function topicChart(rows) {
    const el = $("#topicChart");
    $("#topicLegend").innerHTML = ["negative", "neutral", "positive"].map((s) => `<span><i style="background:var(--${s.slice(0, 3)})"></i>${t(s)}</span>`).join("");
    if (!rows.length) { el.innerHTML = `<div class="empty">${t("noData")}</div>`; return; }
    const max = Math.max(...rows.map((r) => r.n));
    el.innerHTML = rows.map((r) => {
      const neu = r.n - r.neg - r.pos, w = (r.n / max) * 100;
      const pct = (v) => (r.n ? (v / r.n) * 100 : 0);
      return `<div class="trow" data-topic="${esc(r.topic)}" style="display:grid;grid-template-columns:minmax(110px,32%) 1fr 48px;gap:10px;align-items:center;padding:5px 0;cursor:pointer">
        <span style="font-size:13px;color:var(--ink-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis">${esc(topicLabel(r.topic))}</span>
        <span style="display:flex;gap:2px;height:14px;width:${w}%">
          ${r.neg ? `<i style="flex:${pct(r.neg)};background:var(--neg);border-start-start-radius:4px;border-end-start-radius:4px"></i>` : ""}
          ${neu ? `<i style="flex:${pct(neu)};background:var(--neu)"></i>` : ""}
          ${r.pos ? `<i style="flex:${pct(r.pos)};background:var(--pos);border-start-end-radius:4px;border-end-end-radius:4px"></i>` : ""}
        </span>
        <span style="text-align:end;font-variant-numeric:tabular-nums;font-weight:600">${fmt(r.n)}</span></div>`;
    }).join("");
    el.querySelectorAll(".trow").forEach((row) => {
      const r = rows.find((x) => x.topic === row.dataset.topic);
      row.addEventListener("mousemove", (e) => showTip(e, `<b>${esc(topicLabel(r.topic))}</b>` +
        ["negative", "neutral", "positive"].map((s) => {
          const v = s === "negative" ? r.neg : s === "positive" ? r.pos : r.n - r.neg - r.pos;
          return `<div class="row"><span><i style="background:var(--${s.slice(0, 3)})"></i>${t(s)}</span><span class="num">${fmt(v)} · ${Math.round((v / r.n) * 100)}%</span></div>`;
        }).join("")));
      row.addEventListener("mouseleave", hideTip);
      row.addEventListener("click", () => { $("#ftopic").value = r.topic; resetFeed(); $("#feedCard").scrollIntoView({ behavior: "smooth" }); });
    });
  }

  function niceTicks(max) {
    const raw = max / 4, mag = 10 ** Math.floor(Math.log10(raw)), f = raw / mag;
    const step = (f <= 1 ? 1 : f <= 2 ? 2 : f <= 5 ? 5 : 10) * mag;
    const out = []; for (let v = 0; v <= max + step * 0.999; v += step) out.push(Math.round(v));
    return out.length < 2 ? [0, step] : out;
  }
  function roundTop(x, y, w, h, r) {
    r = Math.min(r, w / 2, h);
    return `M${x},${y + h}V${y + r}Q${x},${y} ${x + r},${y}H${x + w - r}Q${x + w},${y} ${x + w},${y + r}V${y + h}Z`;
  }

  /* ---------------- panels ---------------- */
  function kpis(tt) {
    const classified = (tt.negative || 0) + (tt.positive || 0);
    const negShare = tt.total ? Math.round(((tt.negative || 0) / tt.total) * 100) : 0;
    const cards = [
      ["k_total", fmt(tt.total || 0), t("k_total_sub")],
      ["k_24", fmt(tt.last24h || 0), t("k_24_sub")],
      ["k_social", fmt(tt.social || 0), t("k_social_sub")],
      ["k_neg", `${nf().format(negShare)}%`, `${fmt(tt.negative || 0)} ${t("items")} · ${fmt(classified)} ${t("k_neg_sub")}`, "neg"],
      ["k_src", fmt(tt.sources || 0), t("k_src_sub")],
    ];
    $("#kpis").innerHTML = cards.map(([k, v, sub, cls]) => `<div class="kpi ${cls || ""}"><div class="lbl">${t(k)}</div><div class="val">${v}</div><div class="sub">${esc(sub)}</div></div>`).join("");
  }

  function sources(cols) {
    $("#sources").innerHTML = cols.map((c) => {
      const lr = c.last_run;
      let st = "off", txt = c.configured ? t("never") : t("notConfigured");
      if (lr && c.configured) {
        st = lr.status === "ok" ? "ok" : lr.status === "error" ? "error" : "off";
        txt = `${t(lr.status) || lr.status} · ${rel(lr.finished_at || lr.started_at)}`;
      }
      const title = lr?.message ? ` title="${esc(lr.message)}"` : "";
      const dotc = st === "ok" ? "var(--green)" : st === "error" ? "var(--red)" : "var(--neu)";
      return `<span class="src"${title}><i class="sw" style="background:${dotc}"></i>${t(c.name)} <span class="st ${st}">${esc(txt)}</span></span>`;
    }).join("");
  }

  function storiesList(rows) {
    $("#stories").innerHTML = rows.length ? rows.map((r) => `<li><span class="badge-n" title="${esc(t("storiesHint"))}">${fmt(r.outlets)}</span>
      <div><a href="${esc(r.url)}" target="_blank" rel="noopener" dir="auto">${esc(r.title)}</a>
      <div class="meta" dir="auto">${esc((r.source_list || "").split(",").slice(0, 4).join(" · "))} · ${rel(r.latest)}</div></div></li>`).join("")
      : `<li class="empty" style="display:block">${t("noData")}</li>`;
  }

  function engagedList(rows) {
    $("#engaged").innerHTML = rows.length ? rows.map((r) => `<div class="eng-card">
      <div class="head"><i class="sw" style="width:8px;height:8px;border-radius:2px;background:${color(r.platform)}"></i>${t(r.platform)} · ${t(r.kind)} · ${rel(r.published_at)}</div>
      <div class="text" dir="auto">${esc(r.title || r.text)}</div>
      <div class="head">${engText(r)} <a href="${esc(r.url)}" target="_blank" rel="noopener" style="margin-inline-start:auto">${t("open")} ↗</a></div></div>`).join("")
      : `<div class="empty">${t("noData")}</div>`;
  }

  function engText(r) {
    const parts = [];
    if (r.views) parts.push(`${compact(r.views)} ${t("views")}`);
    if (r.likes) parts.push(`${compact(r.likes)} ${t("likes")}`);
    if (r.comments) parts.push(`${compact(r.comments)} ${t("cmts")}`);
    if (r.shares) parts.push(`${compact(r.shares)} ${t("shares")}`);
    return parts.join(" · ");
  }

  /* ---------------- feed ---------------- */
  function feedQuery() {
    const p = new URLSearchParams({ days: state.days, page: state.page, size: 30 });
    if (state.sent) p.set("sentiment", state.sent);
    const map = { q: "#fq", origin: "#forigin", platform: "#fplatform", topic: "#ftopic", kind: "#fkind", sort: "#fsort" };
    for (const [k, s] of Object.entries(map)) if ($(s).value) p.set(k, $(s).value);
    if ($("#fflag").checked) p.set("flagged", "1");
    return p;
  }
  function resetFeed() { state.page = 1; loadFeed(false); }
  // which filters narrow the feed (so an empty result explains itself instead of saying "run now")
  function activeFilters() {
    const out = [];
    if (state.sent) out.push(t(state.sent));
    for (const s of ["#forigin", "#fplatform", "#ftopic", "#fkind"]) { const el = $(s); if (el.value) out.push(el.options[el.selectedIndex].text); }
    if ($("#fq").value) out.push(`“${$("#fq").value}”`);
    if ($("#fflag").checked) out.push(t("flag"));
    return out;
  }
  function emptyFeed() {
    const f = activeFilters();
    if (!f.length) return `<div class="empty">${t("noData")}</div>`;
    return `<div class="empty">${t("noMatch")}<div style="margin-top:6px;font-size:13px">${t("activeFilters")}: ${f.map(esc).join(" · ")}</div>
      <div style="margin-top:10px;display:flex;gap:8px;justify-content:center;flex-wrap:wrap">
      <button class="btn ghost small" data-empty="clear">${t("clearFilters")}</button>
      ${Number(state.days) < 30 ? `<button class="btn ghost small" data-empty="widen">${t("widen")}</button>` : ""}</div></div>`;
  }
  $("#feed").addEventListener("click", (e) => {
    const b = e.target.closest("[data-empty]"); if (!b) return;
    if (b.dataset.empty === "clear") {
      ["#forigin", "#fplatform", "#ftopic", "#fkind"].forEach((s) => ($(s).value = "")); $("#fq").value = ""; $("#fflag").checked = false;
      state.sent = ""; renderSentBar(state.sentCounts); loadAll();
    } else { state.days = 30; const d = document.querySelector(`[data-days="30"]`); if (d) d.click(); else loadAll(); }
  });

  async function loadFeed(append) {
    const data = await (await fetch("/api/items?" + feedQuery())).json();
    $("#feedCount").textContent = `${fmt(data.total)} ${t("items")}`;
    const html = data.items.map(itemHtml).join("");
    if (append) $("#feed").insertAdjacentHTML("beforeend", html);
    else $("#feed").innerHTML = html || emptyFeed();
    $("#more").hidden = data.page * data.size >= data.total;
  }

  function itemHtml(r) {
    const head = r.title ? `<div class="title" dir="auto">${esc(r.title)}</div>` : "";
    const text = r.text ? `<div class="text" dir="auto">${esc(r.text)}</div>` : "";
    return `<article class="item" data-id="${r.id}">
      <div style="min-width:0">
        <div class="head"><i class="pdot" style="background:${color(r.platform)}"></i><span class="plat">${t(r.platform)}</span>·<span>${t(r.kind)}</span>${r.source_name ? `·<span class="src-name" dir="auto">${esc(r.source_name)}</span>` : ""}·<span>${rel(r.published_at || r.collected_at)}</span></div>
        ${head}${text}
        <div class="foot-row">
          <span class="sent ${r.sentiment}">${t(r.sentiment)}</span>
          ${(r.topics || []).map((k) => `<span class="chip">${esc(topicLabel(k))}</span>`).join("")}
          <span class="eng">${engText(r)}</span>
        </div>
      </div>
      <div class="side">
        <a class="icon-btn" href="${esc(r.url)}" target="_blank" rel="noopener" title="${t("open")}" aria-label="${t("open")}"><svg class="i" viewBox="0 0 24 24"><path d="M7 17L17 7M9 7h8v8"/></svg></a>
        <button class="icon-btn flag ${r.flagged ? "on" : ""}" title="${t("flag")}" aria-pressed="${!!r.flagged}" aria-label="${t("flag")}"><svg class="i" viewBox="0 0 24 24"><path d="M5 21V4M5 4h11l-2 4 2 4H5"/></svg></button>
      </div></article>`;
  }

  $("#feed").addEventListener("click", async (e) => {
    const flag = e.target.closest(".flag");
    if (flag) {
      const id = flag.closest(".item").dataset.id, on = !flag.classList.contains("on");
      flag.classList.toggle("on", on); flag.setAttribute("aria-pressed", on);
      await fetch(`/api/items/${id}/flag`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ flagged: on }) });
      return;
    }
    const txt = e.target.closest(".text");
    if (txt) txt.classList.toggle("open");
  });

  /* ---------------- load ---------------- */
  async function loadOverview() {
    const d = await (await fetch(`/api/overview?days=${state.days}${state.sent ? "&sentiment=" + state.sent : ""}`)).json();
    state.sentCounts = d.sentiment_counts; renderSentBar(d.sentiment_counts);
    kpis(d.totals); sources(d.collectors);
    $("#sources").insertAdjacentHTML("beforeend", `<span class="src" title="${esc(t("aiHint"))}"><i class="sw" style="background:${d.ai_review ? "var(--green)" : "var(--neu)"}"></i>${t("aiReview")} <span class="st">${d.ai_review ? t("aiOn") : t("aiOff")}</span></span>`); timeline(d.timeline); topicChart(d.topics);
    storiesList(d.stories); intlList(d.international, d.intl_outlets); engagedList(d.top_social); setRunning(d.run_state.running);
  }
  const loadAll = () => Promise.all([loadOverview(), loadFeed(false), loadReports()]);

  function setRunning(on) {
    const b = $("#runBtn");
    b.disabled = on; b.classList.toggle("running", on);
    b.querySelector("[data-i18n]").textContent = on ? t("running") : t("run");
    if (on && !state.polling) {
      state.polling = setInterval(async () => {
        const s = await (await fetch("/api/run")).json();
        if (!s.running) { clearInterval(state.polling); state.polling = null; setRunning(false); loadAll(); }
      }, 2500);
    }
  }

  /* ---------------- foreign media ---------------- */
  function intlList(rows, outlets) {
    $("#intlOutlets").innerHTML = (outlets || []).map((o) =>
      `<button class="outlet" data-o="${esc(o.source_name)}" dir="auto">${esc(o.source_name)} <b>${fmt(o.n)}</b></button>`).join("");
    $("#intlList").innerHTML = rows && rows.length ? rows.map((r) => `<li><span class="badge-n lang">${t("lang_" + (r.lang || "en"))}</span>
      <div><a href="${esc(r.url)}" target="_blank" rel="noopener" dir="auto">${esc(r.title)}</a>
      <div class="meta" dir="auto">${esc((r.source_list || "").split(",").slice(0, 4).join(" · "))} · ${rel(r.latest)}</div></div></li>`).join("")
      : `<li class="empty" style="display:block">${t("noData")}</li>`;
  }
  function showIntl(q) {
    $("#forigin").value = "international"; $("#fq").value = q || ""; resetFeed();
    $("#feedCard").scrollIntoView({ behavior: "smooth" });
  }
  $("#intlAll").addEventListener("click", () => showIntl(""));
  $("#intlOutlets").addEventListener("click", (e) => { const b = e.target.closest(".outlet"); if (b) showIntl(b.dataset.o); });

  /* ---------------- sentiment filter ---------------- */
  function renderSentBar(counts) {
    const opts = [["", t("all"), ""], ["negative", t("negative"), "▼"], ["neutral", t("neutral"), "●"], ["positive", t("positive"), "▲"]];
    $("#sentBar").innerHTML = `<span class="sb-label">${t("sentFilter")}</span><div class="sbs" role="group">` + opts.map(([v, l, ic]) =>
      `<button class="sb ${v || "all"} ${state.sent === v ? "on" : ""}" data-s="${v}" aria-pressed="${state.sent === v}">${ic ? `<i></i>` : ""}${l}${counts && v ? ` <b>${fmt(counts[v] || 0)}</b>` : ""}</button>`).join("") + `</div>`;
  }
  $("#sentBar").addEventListener("click", (e) => {
    const b = e.target.closest(".sb"); if (!b) return;
    state.sent = b.dataset.s; state.page = 1; renderSentBar(state.sentCounts); loadAll();
  });

  /* ---------------- daily report ---------------- */
  let reportPoll = null;
  async function loadReports() {
    const d = await (await fetch("/api/reports")).json();
    $("#reportHint").textContent = d.state.error ? `⚠ ${d.state.error}` : t("reportAuto")(d.report_time);
    const sel = $("#reportList");
    sel.innerHTML = d.reports.length
      ? d.reports.map((r) => `<option value="${r}">${new Date(r + "T12:00").toLocaleDateString(state.lang === "ar" ? "ar-EG" : "en-GB", { weekday: "long", day: "numeric", month: "long" })}</option>`).join("")
      : `<option value="">${t("reportNone")}</option>`;
    sel.disabled = !d.reports.length;
    const open = $("#reportOpen");
    open.style.display = d.reports.length ? "" : "none";
    open.href = d.reports.length ? `/reports/${sel.value}` : "#";
    const g = $("#reportGen");
    g.disabled = d.state.running;
    g.textContent = d.state.running ? t("reportBusy") : t("reportGen");
    if (d.state.running && !reportPoll) reportPoll = setInterval(async () => {
      const s = await (await fetch("/api/reports")).json();
      if (!s.state.running) { clearInterval(reportPoll); reportPoll = null; await loadReports(); if (s.state.last) window.open(`/reports/${s.state.last}`, "_blank"); }
    }, 3000);
  }
  $("#reportList").addEventListener("change", (e) => ($("#reportOpen").href = `/reports/${e.target.value}`));
  $("#reportGen").addEventListener("click", async () => { await fetch("/api/reports", { method: "POST" }); loadReports(); });

  /* ---------------- events ---------------- */
  $("#runBtn").addEventListener("click", async () => { setRunning(true); await fetch("/api/run", { method: "POST" }); });
  $("#lang").addEventListener("click", () => { state.lang = state.lang === "ar" ? "en" : "ar"; store.set("lang", state.lang); applyLang(); loadAll(); });
  $("#theme").addEventListener("click", () => {
    const cur = document.documentElement.dataset.theme || (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
    const next = cur === "dark" ? "light" : "dark";
    document.documentElement.dataset.theme = next; store.set("theme", next);
  });
  document.querySelectorAll("#period button").forEach((b) => b.addEventListener("click", () => {
    state.days = +b.dataset.days; store.set("days", state.days);
    document.querySelectorAll("#period button").forEach((x) => x.classList.toggle("on", x === b));
    state.page = 1; loadAll();
  }));
  $("#exportBtn").addEventListener("click", (e) => { e.stopPropagation(); $("#exportPop").hidden = !$("#exportPop").hidden; });
  document.addEventListener("click", () => ($("#exportPop").hidden = true));
  $("#expCsv").addEventListener("click", () => (location.href = "/api/export.csv?" + feedQuery()));
  $("#expJson").addEventListener("click", () => (location.href = "/api/export.json?" + feedQuery()));
  let deb;
  $("#fq").addEventListener("input", () => { clearTimeout(deb); deb = setTimeout(resetFeed, 300); });
  ["#forigin", "#fplatform", "#ftopic", "#fkind", "#fsort", "#fflag"].forEach((s) => $(s).addEventListener("change", resetFeed));
  $("#more").addEventListener("click", () => { state.page++; loadFeed(true); });

  /* ---------------- init ---------------- */
  (async () => {
    const th = store.get("theme", null); if (th) document.documentElement.dataset.theme = th;
    document.querySelectorAll("#period button").forEach((x) => x.classList.toggle("on", +x.dataset.days === state.days));
    state.topics = (await (await fetch("/api/config")).json()).topics;
    applyLang();
    await loadAll();
    setInterval(() => { if (!state.polling) loadOverview(); }, 60000);
  })();
})();
