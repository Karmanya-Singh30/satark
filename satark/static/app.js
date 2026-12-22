"use strict";

const T = {
  en: {
    title: "Check a message before you act on it",
    lead: "Paste an SMS or WhatsApp message. Satark points out the scam tricks in it and tells you what to do next.",
    messageLabel: "Message", senderLabel: "Sender", optional: "(optional)",
    useAi: "Ask the local AI for a second opinion", check: "Check message", shot: "Check a screenshot",
    seen: "Reported before",
    rtTitle: "Could a scammer reword this to get past Satark?", rtRun: "Try to fool Satark", rtBusy: "Rewriting…",
    rtNote: "Satark rewrites the message a few words at a time, the way scammers do, and keeps any change that lowers its own score.",
    rtStart: (n) => `Original message: ${n} / 100`, rtStep: (e, n) => `${e}: ${n} / 100`,
    rtFooled: (k) => `Satark was fooled after ${k} ${k === 1 ? "change" : "changes"}. A message reworded like this would show "No scam signs found", so treat any message asking for money, codes or app installs with care, whatever Satark says.`,
    rtHeld: (k, n) => `Satark still flags it after ${k} ${k === 1 ? "change" : "changes"}: the best rewrite only brought the score to ${n} / 100.`,
    seenItem: (src, date, full) => `${src} reported a message worded very much like this one${date ? (full ? " on " : " in ") + date : ""}.`, seenLink: "Read the report (opens the website)",
    reading: "Reading the screenshot…", try: "Try a sample:",
    s1: "Electricity bill", s2: "Digital arrest", s3: "Disguised KYC", s4: "Genuine bank OTP",
    emptyTitle: "What Satark looks for",
    e1: "Links that copy a bank or government website", e2: "Requests for your OTP, PIN or a fee",
    e3: "Threats of arrest, blocked accounts or power cuts", e4: "Letters and symbols used to sneak past spam filters",
    privacy: "Your message goes to the Satark server to be checked. Satark doesn't save it or pass it to any other service.",
    foot: "Satark gives advice, not a guarantee. If you have lost money, call 1930 now.",
    inMessage: "In the message", why: "Why", minor: "Minor signs, not enough to warn", todo: "What to do", warnTitle: "Warn your family",
    copy: "Copy", copied: "Copied", whatsapp: "Share on WhatsApp", reportTitle: "Report draft",
    reportNote: "Satark doesn't file anything. Paste this into cybercrime.gov.in or Sanchar Saathi (Chakshu) yourself, or keep it ready when you call 1930.",
    tech: "How Satark decided", risk: (n) => `Risk ${n} out of 100`,
    noSigns: "None of Satark's checks matched this message.",
    protective: (q) => `It also contains a normal safety line: “${q}”.`,
    src: { rules: "found by the rules", "text model": "from the text model", "local AI": "from the local AI, quote checked", "rules + local AI": "found by the rules, confirmed by the local AI" },
    empty: "Paste a message to check.", failed: "Satark couldn't check the message. Please try again in a little while.",
    tWithout: "If the highlighted parts were removed", tRule: "Rule evidence", tModel: "Text model", tModelVal: (p, w) => `${p}% scam-like${w ? `, leaning on “${w}”` : ""}`,
    tAi: "Local AI", tLinks: "Links", tNone: "none", tAiSays: "The AI's reading", tRejected: "Quotes thrown away",
    aiStatus: { ok: (m, s) => `${m} answered in ${s}s`, off: () => "not running (Satark works without it)", skipped: () => "not asked", error: () => "gave an answer Satark couldn't read, so it was ignored" },
    dropped: (n) => `${n} quote${n === 1 ? "" : "s"} not found in the message were thrown away`,
    official: (b) => `official site of ${b}`,
  },
  hi: {
    title: "किसी संदेश पर कुछ करने से पहले उसे जाँचें",
    lead: "एसएमएस या व्हाट्सऐप संदेश पेस्ट करें। Satark उसमें ठगी की चालें दिखाता है और बताता है कि आगे क्या करें।",
    messageLabel: "संदेश", senderLabel: "भेजने वाला", optional: "(ज़रूरी नहीं)",
    useAi: "लोकल एआई से दूसरी राय लें", check: "संदेश जाँचें", shot: "स्क्रीनशॉट जाँचें",
    seen: "पहले भी रिपोर्ट हुआ",
    rtTitle: "क्या ठग शब्द बदलकर Satark को चकमा दे सकता है?", rtRun: "Satark को चकमा देकर देखें", rtBusy: "शब्द बदले जा रहे हैं…",
    rtNote: "Satark ठगों की तरह संदेश के कुछ शब्द बदलता है और हर वह बदलाव रखता है जिससे उसका अपना स्कोर घटे।",
    rtStart: (n) => `मूल संदेश: ${n} / 100`, rtStep: (e, n) => `${e}: ${n} / 100`,
    rtFooled: (k) => `${k} बदलाव के बाद Satark चकमा खा गया। ऐसे बदले हुए संदेश पर "ठगी के संकेत नहीं मिले" दिखता, इसलिए पैसे, कोड या ऐप माँगने वाले किसी भी संदेश से सावधान रहें, Satark कुछ भी कहे।`,
    rtHeld: (k, n) => `${k} बदलाव के बाद भी Satark इसे पकड़ता है: सबसे अच्छा बदलाव स्कोर को सिर्फ़ ${n} / 100 तक ला सका।`,
    seenItem: (src, date) => `${src} ने${date ? " " + date + " में" : ""} लगभग ऐसा ही संदेश रिपोर्ट किया था।`, seenLink: "रिपोर्ट पढ़ें (वेबसाइट खुलेगी)",
    reading: "स्क्रीनशॉट पढ़ा जा रहा है…", try: "नमूना आज़माएँ:",
    s1: "बिजली बिल", s2: "डिजिटल अरेस्ट", s3: "छिपा हुआ केवाईसी", s4: "असली बैंक ओटीपी",
    emptyTitle: "Satark क्या देखता है",
    e1: "बैंक या सरकारी वेबसाइट की नकल वाले लिंक", e2: "ओटीपी, पिन या फीस की माँग",
    e3: "गिरफ्तारी, खाता बंद या बिजली कटने की धमकी", e4: "स्पैम फ़िल्टर से बचने के लिए बदले गए अक्षर",
    privacy: "आपका संदेश जाँच के लिए Satark के सर्वर पर जाता है। Satark उसे न सहेजता है, न किसी और सेवा को भेजता है।",
    foot: "Satark सलाह देता है, गारंटी नहीं। अगर पैसे गए हैं तो अभी 1930 पर फ़ोन करें।",
    inMessage: "संदेश में", why: "क्यों", minor: "छोटे संकेत, चेतावनी के लिए काफ़ी नहीं", todo: "अब क्या करें", warnTitle: "परिवार को सावधान करें",
    copy: "कॉपी करें", copied: "कॉपी हो गया", whatsapp: "व्हाट्सऐप पर भेजें", reportTitle: "शिकायत का मसौदा",
    reportNote: "Satark कुछ दर्ज नहीं करता। इसे खुद cybercrime.gov.in या संचार साथी (चक्षु) पर पेस्ट करें, या 1930 पर फ़ोन करते समय तैयार रखें।",
    tech: "Satark ने कैसे तय किया", risk: (n) => `जोखिम 100 में से ${n}`,
    noSigns: "Satark की कोई भी जाँच इस संदेश से मेल नहीं खाई।",
    protective: (q) => `इसमें एक सामान्य सुरक्षा पंक्ति भी है: “${q}”।`,
    src: { rules: "नियमों से मिला", "text model": "टेक्स्ट मॉडल से", "local AI": "लोकल एआई से, उद्धरण जाँचा गया", "rules + local AI": "नियमों से मिला, लोकल एआई ने पुष्टि की" },
    empty: "जाँचने के लिए संदेश पेस्ट करें।", failed: "Satark संदेश नहीं जाँच पाया। थोड़ी देर बाद फिर कोशिश करें।",
    tWithout: "हाइलाइट किए हिस्से हटाने पर", tRule: "नियमों के सबूत", tModel: "टेक्स्ट मॉडल", tModelVal: (p, w) => `${p}% ठगी जैसा${w ? `, “${w}” के आधार पर` : ""}`,
    tAi: "लोकल एआई", tLinks: "लिंक", tNone: "कोई नहीं", tAiSays: "एआई की राय", tRejected: "हटाए गए उद्धरण",
    aiStatus: { ok: (m, s) => `${m} ने ${s} सेकंड में जवाब दिया`, off: () => "नहीं चल रहा (Satark इसके बिना भी काम करता है)", skipped: () => "नहीं पूछा गया", error: () => "जवाब पढ़ा नहीं जा सका, इसलिए छोड़ दिया" },
    dropped: (n) => `संदेश में न मिलने वाले ${n} उद्धरण हटा दिए गए`,
    official: (b) => `${b} की आधिकारिक साइट`,
  },
};

const SAMPLES = {
  electricity: { sender: "9123400005", message: "Dear Consumer Your Electricity power will be disconnected tonight at 9.30 pm from electricity office because your previous month bill was not updated. Please immediately contact our electricity officer 9123400005. Thank you" },
  arrest: { sender: "", message: "This is Inspector Rathore from Mumbai Cyber Crime Branch. A FedEx parcel booked with your Aadhaar contains MDMA and 5 fake passports. A non-bailable arrest warrant has been issued. Stay on the video call for your statement and do not tell anyone, this is a confidential investigation." },
  disguised: { sender: "VK-SBlNFO", message: "D e a r  c u s t o m e r, y0ur SBI Y0NO acc\u200bount will be bl0cked t0day. Upd\u0430te P\u0410N n0w: https://www.\u043enlinesbi.sbi/kyc" },
  otp: { sender: "AX-HDFCBK-T", message: "483920 is your OTP for login to HDFC Bank NetBanking. Valid for 5 mins. Do not share this OTP with anyone. HDFC Bank never asks for OTP. -HDFC Bank" },
};

const SIGNS = {
  scam: '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M15 2h18l13 13v18L33 46H15L2 33V15z" fill="currentColor"/><path d="M21 11h6v17h-6zm0 21h6v6h-6z" fill="#a3161f"/></svg>',
  careful: '<svg viewBox="0 0 48 48" aria-hidden="true"><path d="M24 3 47 44H1z" fill="#7a4b00"/><path d="M21 17h6v14h-6zm0 18h6v5h-6z" fill="#fff0c7"/></svg>',
  clear: '<svg viewBox="0 0 48 48" aria-hidden="true"><circle cx="24" cy="24" r="21" fill="none" stroke="currentColor" stroke-width="4"/><path d="M21 21h6v16h-6zm0-10h6v6h-6z" fill="currentColor"/></svg>',
};

/* Strings added by the accessible redesign. */
Object.assign(T.en, {
  egCaption: "Example: mark 1 scares you, mark 2 rushes you.",
  senderHint: "For example VM-SBIBNK or a phone number.",
  helpH: "Already lost money?", helpP: "Call the cyber-crime helpline now.", call: "Call 1930",
  again: "Check another message", subClear: "This does not prove the message is safe.",
  todo: "What to do now", listen: "Listen", stopListen: "Stop listening",
  paidH: "Already paid, or shared an OTP or PIN?",
  paidP: "Call 1930 right away and also call your bank. You can report it at cybercrime.gov.in.",
  more: "Also", why: "Why Satark says this", whyClear: "The message",
  from: "From", unknownSender: "Unknown sender", checking: "Checking the message",
  whatsapp: "Send on WhatsApp", copyFail: "Could not copy. Press and hold the text to copy it.",
});
Object.assign(T.hi, {
  egCaption: "नमूना: निशान 1 डराता है, निशान 2 जल्दी करवाता है।",
  senderHint: "जैसे VM-SBIBNK या कोई फ़ोन नंबर।",
  helpH: "क्या पैसे जा चुके हैं?", helpP: "साइबर अपराध हेल्पलाइन पर अभी फ़ोन करें।", call: "1930 पर फ़ोन करें",
  again: "दूसरा संदेश जाँचें", subClear: "इससे यह साबित नहीं होता कि संदेश सुरक्षित है।",
  todo: "अब क्या करें", listen: "सुनें", stopListen: "सुनना बंद करें",
  paidH: "क्या पैसे भेज दिए, या ओटीपी/पिन बता दिया?",
  paidP: "तुरंत 1930 पर फ़ोन करें और अपने बैंक को भी बताएँ। cybercrime.gov.in पर शिकायत दर्ज कर सकते हैं।",
  more: "साथ ही", why: "Satark ऐसा क्यों कहता है", whyClear: "संदेश",
  from: "भेजने वाला", unknownSender: "अनजान भेजने वाला", checking: "संदेश जाँचा जा रहा है",
  whatsapp: "व्हाट्सऐप पर भेजें", copyFail: "कॉपी नहीं हो पाया। लिखे हुए को दबाकर रखें और कॉपी करें।",
});

const EXAMPLE = {
  en: [["Your "], ["power", 1], [" "], ["will be cut", 1], [" "], ["tonight", 2], [". Call 9123400005."]],
  hi: [["आपकी", 1], [" "], ["बिजली काट दी जाएगी", 1], [", "], ["आज", 2], [" "], ["रात ही", 2], ["। 9123400005 पर फ़ोन करें।"]],
};

let lang = localStorage.getItem("satark-lang") || "en";
let last = null;
const $ = (s, el = document) => el.querySelector(s);

function t(key) { return T[lang][key] ?? T.en[key]; }

function applyLang() {
  document.documentElement.lang = lang;
  document.querySelectorAll("[data-i18n]").forEach((el) => {
    const v = t(el.dataset.i18n);
    if (typeof v === "string") el.textContent = v;
  });
  document.querySelectorAll(".lang button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.lang === lang)));
  const seenN = new Set();
  $("#eg-text").replaceChildren(...EXAMPLE[lang === "hi" ? "hi" : "en"].map(([text, n]) => {
    if (!n) return document.createTextNode(text);
    const m = el("mark", {}, text);
    if (!seenN.has(n)) { seenN.add(n); m.dataset.n = n; }
    return m;
  }));
  stopSpeech();
  if (last) render(last);
}

function el(tag, attrs = {}, text) {
  const e = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
  if (text !== undefined) e.textContent = text;
  return e;
}

/* Build the message with <mark> around evidence, without ever using innerHTML on message text.
   Positions from the server count Unicode code points, so work on Array.from(message), not UTF-16 units. */
function highlighted(message, evidence) {
  const chars = Array.from(message);
  const n = chars.length;
  const owners = Array.from({ length: n + 1 }, () => []);
  evidence.forEach((ev, i) => {
    for (const [s, e] of ev.spans || []) {
      for (let k = Math.max(0, s); k < Math.min(n, e); k++) owners[k].push(i);
    }
  });
  const frag = document.createDocumentFragment();
  const numbered = new Set();
  let k = 0;
  while (k < n) {
    const key = owners[k].join(",");
    let j = k + 1;
    while (j < n && owners[j].join(",") === key) j++;
    const piece = chars.slice(k, j).join("");
    if (key) {
      const first = evidence[owners[k][0]];
      const titles = [...new Set(owners[k].map((i) => title(evidence[i])))].join("; ");
      const m = el("mark", { class: `k-${first.kind}`, title: titles, "data-ev": key, tabindex: "0" }, piece);
      const fresh = owners[k].filter((i) => !numbered.has(i));
      fresh.forEach((i) => numbered.add(i));
      if (fresh.length) m.dataset.n = fresh.map((i) => i + 1).join(" ");
      frag.append(m);
    } else {
      frag.append(document.createTextNode(piece));
    }
    k = j;
  }
  return frag;
}

function title(ev) { return lang === "hi" && ev.title_hi ? ev.title_hi : ev.title; }

/* Tapping a highlight outlines its reason, and tapping a reason outlines its words. */
function link(out, visible) {
  const rows = [...out.querySelectorAll(".evidence li[data-i]")];
  const marks = [...out.querySelectorAll(".message-view mark")];
  const clear = () => { rows.forEach((r) => r.classList.remove("active")); marks.forEach((m) => m.classList.remove("active")); };
  const activate = (ids) => {
    clear();
    marks.filter((m) => m.dataset.ev.split(",").some((i) => ids.includes(i))).forEach((m) => m.classList.add("active"));
    const hit = rows.filter((r) => ids.includes(r.dataset.i));
    hit.forEach((r) => r.classList.add("active"));
    return hit[0];
  };
  marks.forEach((m) => {
    const go = () => { const r = activate(m.dataset.ev.split(",")); if (r) r.scrollIntoView({ block: "nearest", behavior: "smooth" }); };
    m.addEventListener("click", go);
    m.addEventListener("keydown", (e) => { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
  });
  rows.forEach((r) => r.addEventListener("click", () => activate([r.dataset.i])));
}

/* "1930" is the one number people must not miss. */
function with1930(node, text) {
  node.textContent = "";
  String(text).split(/(1930)/).forEach((part) => {
    if (part) node.append(part === "1930" ? el("span", { class: "nowrap zero1930" }, part) : document.createTextNode(part));
  });
  return node;
}

/* Read the verdict aloud, only with a voice that runs on this device. */
function localVoice() {
  if (!("speechSynthesis" in window)) return null;
  return speechSynthesis.getVoices().find((v) => v.localService && v.lang.toLowerCase().startsWith(lang)) || null;
}

function stopSpeech() {
  if ("speechSynthesis" in window) speechSynthesis.cancel();
}

function setupListen(button, text) {
  const show = () => { button.hidden = !localVoice(); };
  show();
  if ("speechSynthesis" in window) speechSynthesis.addEventListener("voiceschanged", show, { once: true });
  let speaking = false, current = null;
  const label = () => { button.textContent = t(speaking ? "stopListen" : "listen"); };
  label();
  button.addEventListener("click", () => {
    speechSynthesis.cancel();
    speaking = !speaking;
    if (speaking) {
      const u = new SpeechSynthesisUtterance(text);
      u.voice = localVoice();
      if (!u.voice) { speaking = false; return; }
      current = u;
      u.lang = lang === "hi" ? "hi-IN" : "en-IN";
      u.onend = u.onerror = () => { if (u === current) { speaking = false; label(); } };
      speechSynthesis.speak(u);
    }
    label();
  });
}

function showView(result) {
  $("#home").hidden = result;
  $("#result").hidden = !result;
}

function goHome() {
  last = null;
  stopSpeech();
  $("#output").replaceChildren();
  $("#message").value = "";
  $("#sender").value = "";
  showView(false);
  window.scrollTo(0, 0);
  $("#h-check").focus();
}

/* Only after a finished check: never from a re-render on language change. */
function revealResult() {
  if (!history.state) history.pushState({ result: true }, "");
  window.scrollTo(0, 0);
  $(".verdict-label").focus({ preventScroll: true });
}

function render(v) {
  last = v;
  const out = $("#output");
  out.replaceChildren($("#tpl-result").content.cloneNode(true));
  out.className = `level-${v.level}`;
  showView(true);
  $(".verdict-icon", out).innerHTML = SIGNS[v.level];
  $(".verdict-label", out).textContent = lang === "hi" ? v.label_hi : v.label;
  const fam = lang === "hi" ? v.family_hi : v.family;
  $(".verdict-family", out).textContent = fam || "";
  $(".verdict-family", out).hidden = !fam;
  $(".meter-fill", out).style.width = `${v.score}%`;
  $(".meter", out).setAttribute("aria-label", t("risk")(v.score));
  $(".meter-text", out).textContent = t("risk")(v.score);
  if (v.level === "clear") {
    // No warning: don't show a half-full risk bar next to "No scam signs found".
    $(".meter", out).hidden = true;
    $(".meter-text", out).hidden = true;
    $(".why-h", out).dataset.i18n = v.evidence.length ? "minor" : "whyClear";
    $(".verdict-sub", out).hidden = false;
    $(".paid", out).hidden = true;
  }
  $(".back", out).addEventListener("click", () => history.back());
  const note = lang === "hi" && v.disagreement_hi ? v.disagreement_hi : v.disagreement;
  if (note) { $(".note", out).textContent = note; $(".note", out).hidden = false; }

  $(".message-view", out).append(highlighted(v.message, v.evidence));
  const from = $(".from", out);
  from.textContent = v.sender ? `${t("from")} ${v.sender}` : t("unknownSender");
  // A reason with no words to mark (the sender, for one) gets its number here.
  v.evidence.forEach((ev, i) => {
    if (ev.kind === "sender" && !(ev.spans || []).length) from.append(el("span", { class: "num" }, String(i + 1)));
  });

  const list = $(".evidence", out);
  if (!v.evidence.length) list.append(el("li", {}, t("noSigns")));
  v.evidence.forEach((ev, i) => {
    const li = el("li", { "data-i": String(i) });
    const title = el("div", { class: "ev-title" }, lang === "hi" && ev.title_hi ? ev.title_hi : ev.title);
    title.append(el("span", { class: "ev-source" }, (T[lang].src[ev.source] || ev.source)));
    const body = el("div");
    body.append(title);
    li.append(el("span", { class: "num" }, String(i + 1)), body);
    const why = lang === "hi" && ev.why_hi ? ev.why_hi : ev.why;
    body.append(el("p", { class: "ev-why" }, why));
    if (ev.quotes && ev.quotes.length && ev.kind !== "link") {
      const q = el("p", { class: "ev-quote" });
      ev.quotes.slice(0, 3).forEach((text, i) => {
        if (i) q.append(document.createTextNode(", "));
        q.append(el("q", {}, text.length > 90 ? text.slice(0, 88) + "…" : text));
      });
      body.append(q);
    }
    list.append(li);
  });
  if (v.protective && v.protective.length) {
    const p = $(".protective", out);
    p.textContent = t("protective")(v.protective[0]);
    p.hidden = false;
  }

  const seen = $(".seen", out);
  (v.seen_before || []).forEach((m) => {
    const li = el("li");
    // Show only as much of the date as the source gave: "2019", "Dec 2019" or "6 Dec 2019".
    const parts = (m.published || "").split("-").map(Number);
    let date = "";
    if (parts[0]) {
      const loc = lang === "hi" ? "hi-IN" : "en-IN";
      const d = new Date(Date.UTC(parts[0], (parts[1] || 1) - 1, parts[2] || 1));
      const opts = parts[2] ? { day: "numeric", month: "short", year: "numeric" } : parts[1] ? { month: "short", year: "numeric" } : { year: "numeric" };
      date = d.toLocaleDateString(loc, { ...opts, timeZone: "UTC" });
    }
    li.append(document.createTextNode(t("seenItem")(m.source_name, date, Boolean(parts[2])) + " "));
    if (/^https:\/\//.test(m.source_url)) {
      li.append(el("a", { href: m.source_url, target: "_blank", rel: "noopener noreferrer" }, t("seenLink")));
    }
    seen.append(li);
  });
  $(".seen-block", out).hidden = !seen.children.length;

  const rt = $(".redteam-block", out);
  rt.hidden = v.level === "clear";
  $(".rt-run", out).addEventListener("click", () => fool(v.message, rt));

  const [first, ...rest] = lang === "hi" ? v.actions_hi : v.actions;
  with1930($(".first-action", out), first || "");
  const acts = $(".actions", out);
  // The "already paid" box already says to call 1930.
  const more = rest.filter((a) => v.level === "clear" || !a.includes("1930"));
  const second = v.level !== "clear" && more.length && !more[0].includes("sancharsaathi") ? more.shift() : "";
  if (second) $(".first-action", out).after(with1930(el("p", { class: "big first-action" }), second));
  more.forEach((a) => acts.append(with1930(el("li"), a)));
  $(".also", out).hidden = !acts.children.length;
  setupListen($(".listen", out), [$(".verdict-label", out).textContent, fam, first, second].filter(Boolean).join(". "));

  const warn = lang === "hi" ? v.family_warning_hi : v.family_warning;
  $(".warn-text", out).textContent = warn;
  $(".wa", out).href = "https://wa.me/?text=" + encodeURIComponent(warn);
  $(".report-text", out).textContent = v.report_text;
  const scamish = v.level !== "clear";
  out.querySelectorAll(".copy-block").forEach((b) => { b.hidden = !scamish; });

  const dl = $(".tech-list", out);
  const row = (k, val) => { dl.append(el("dt", {}, k)); dl.append(el("dd", {}, val)); };
  if (v.counterfactual) row(t("tWithout"), `${v.counterfactual.score} / 100`);
  row(t("tRule"), `${Math.round(v.rule_risk * 100)} / 100`);
  if (v.text_model) row(t("tModel"), t("tModelVal")(Math.round(v.text_model.probability * 100), v.text_model.pushed_by.slice(0, 3).join("”, “")));
  const ai = v.local_ai;
  let aiText = (T[lang].aiStatus[ai.status] || T.en.aiStatus.off)(ai.model, ai.seconds);
  if (ai.status === "ok" && ai.dropped_quotes) aiText += `; ${t("dropped")(ai.dropped_quotes)}`;
  row(t("tAi"), aiText);
  if (ai.status === "ok" && ai.explanation) row(t("tAiSays"), ai.explanation);
  if (ai.status === "ok" && ai.rejected && ai.rejected.length) row(t("tRejected"), ai.rejected.map((q) => `“${q}”`).join(", "));
  row(t("tLinks"), v.links.length ? v.links.map((l) => l.official_for ? `${l.domain} (${t("official")(l.official_for)})` : l.domain).join(", ") : t("tNone"));

  applyStrings(out);
  link(out);
}

function applyStrings(root) {
  root.querySelectorAll("[data-i18n]").forEach((e) => {
    const v = t(e.dataset.i18n);
    if (typeof v === "string") e.textContent = v;
  });
}

async function checkImage(blob) {
  const err = $("#message-error");
  err.hidden = true;
  const btn = $("#submit");
  btn.disabled = true;
  const typed = $("#message").value;
  const id = ++latest;
  showView(false);
  $("#message").value = t("reading");
  $("#status").textContent = t("reading");
  const spin = setTimeout(() => btn.classList.add("busy"), 200);
  try {
    const form = new FormData();
    form.append("image", blob, "screenshot.png");
    const res = await fetch(`/api/check-image?use_ai=${$("#use-ai").checked}`, { method: "POST", body: form });
    const data = await res.json();
    if (id !== latest) return;
    if (!res.ok) throw new Error(data.detail || "failed");
    $("#message").value = data.message;
    $("#sender").value = "";
    render(data);
    revealResult();
  } catch (e) {
    if (id !== latest) return;
    $("#message").value = typed;
    err.textContent = e.message && e.message !== "failed" && !e.message.includes("fetch") ? e.message : t("failed");
    err.hidden = false;
    showView(false);
    err.scrollIntoView({ block: "center" });
  } finally {
    clearTimeout(spin);
    if (id === latest) {
      $("#status").textContent = "";
      btn.classList.remove("busy");
      btn.disabled = false;
    }
  }
}

async function fool(message, block) {
  const btn = $(".rt-run", block), list = $(".rt-steps", block), result = $(".rt-result", block);
  btn.disabled = true;
  btn.textContent = t("rtBusy");
  list.replaceChildren();
  result.hidden = true;
  try {
    const res = await fetch("/api/redteam", {
      method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ message }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "failed");
    data.steps.forEach((st, i) => list.append(el("li", {}, i === 0 ? t("rtStart")(st.score) : t("rtStep")(st.edit, st.score))));
    const k = data.steps.length - 1;
    result.textContent = data.fooled ? t("rtFooled")(k) : t("rtHeld")(k, data.steps[k].score);
    result.hidden = false;
  } catch (e) {
    result.textContent = t("failed");
    result.hidden = false;
  } finally {
    btn.disabled = false;
    btn.textContent = t("rtRun");
  }
}

let latest = 0;

async function check() {
  const message = $("#message").value.trim();
  const err = $("#message-error");
  if (!message) { err.textContent = t("empty"); err.hidden = false; $("#message").focus(); return; }
  err.hidden = true;
  const btn = $("#submit");
  btn.disabled = true;
  stopSpeech();
  $("#status").textContent = t("checking");
  const spin = setTimeout(() => btn.classList.add("busy"), 200);
  const sender = $("#sender").value.trim();
  const id = ++latest;
  try {
    const res = await fetch("/api/check", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, sender: sender || null, use_ai: $("#use-ai").checked }),
    });
    const data = await res.json();
    if (id !== latest) return;
    if (!res.ok) throw new Error(data.detail || "failed");
    render({ ...data, sender });
    revealResult();
  } catch (e) {
    if (id !== latest) return;
    err.textContent = e.message && e.message !== "failed" && !e.message.includes("fetch") ? e.message : t("failed");
    err.hidden = false;
    showView(false);
    err.scrollIntoView({ block: "center" });
  } finally {
    clearTimeout(spin);
    if (id === latest) {
      $("#status").textContent = "";
      btn.classList.remove("busy");
      btn.disabled = false;
    }
  }
}

document.addEventListener("DOMContentLoaded", async () => {
  applyLang();
  $("#form").addEventListener("submit", (e) => { e.preventDefault(); check(); });
  $("#message").addEventListener("input", () => { $("#message-error").hidden = true; });
  document.querySelectorAll(".lang button").forEach((b) => b.addEventListener("click", () => {
    lang = b.dataset.lang; localStorage.setItem("satark-lang", lang); applyLang();
  }));
  const setSize = (size) => {
    document.documentElement.dataset.size = size;
    document.querySelectorAll(".sizes button").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.size === size)));
  };
  setSize(localStorage.getItem("satark-size") || "0");
  document.querySelectorAll(".sizes button").forEach((b) => b.addEventListener("click", () => {
    localStorage.setItem("satark-size", b.dataset.size); setSize(b.dataset.size);
  }));
  document.querySelectorAll("[data-sample]").forEach((b) => b.addEventListener("click", () => {
    const s = SAMPLES[b.dataset.sample];
    $("#message").value = s.message; $("#sender").value = s.sender; check();
  }));
  document.addEventListener("click", async (e) => {
    const btn = e.target.closest(".copy");
    if (!btn || !last) return;
    const text = btn.dataset.copy === "warn" ? (lang === "hi" ? last.family_warning_hi : last.family_warning) : last.report_text;
    let ok = true;
    try { await navigator.clipboard.writeText(text); } catch { ok = false; }
    btn.textContent = t(ok ? "copied" : "copyFail");
    $("#status").textContent = t(ok ? "copied" : "copyFail");
    setTimeout(() => { btn.textContent = t("copy"); }, ok ? 1500 : 5000);
  });

  try {
    const s = await (await fetch("/api/status")).json();
    $("#ai-row").hidden = !s.local_ai;
    $("#shot-btn").hidden = !s.screenshots;
  } catch { /* status is optional */ }

  // Opened from the Android share sheet (Web Share Target) or a link with ?text=
  // Opened from the Android share sheet: the service worker (or /share) puts the text in the
  // URL fragment, which is never sent to a server.
  if (history.state) history.replaceState(null, "");
  window.addEventListener("popstate", () => { if (!$("#result").hidden) goHome(); });
  $("#shot").addEventListener("change", (e) => { const f = e.target.files[0]; if (f) checkImage(f); e.target.value = ""; });
  if (location.hash === "#share-image" && "caches" in window) {
    history.replaceState(null, "", "/");
    const cache = await caches.open("satark-shared");
    const res = await cache.match("/shared-image");
    if (res) { await cache.delete("/shared-image"); checkImage(await res.blob()); }
  }
  if (location.hash.startsWith("#share=")) {
    const shared = decodeURIComponent(location.hash.slice(7));
    history.replaceState(null, "", "/");
    if (shared.trim()) { $("#message").value = shared; check(); }
  }

  if ("serviceWorker" in navigator) navigator.serviceWorker.register("/sw.js").catch(() => {});
});
