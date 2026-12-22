// Loads the real page from the running Satark server in jsdom, clicks the samples and checks what renders.
import { JSDOM } from "jsdom";
const base = "http://127.0.0.1:8000";
const html = await (await fetch(base + "/")).text();
const dom = new JSDOM(html, { url: base + "/", runScripts: "dangerously", resources: "usable", pretendToBeVisual: true,
  beforeParse(w) { w.fetch = (u, o) => fetch(new URL(u, base), o); w.matchMedia = () => ({ matches: false }); w.HTMLElement.prototype.scrollIntoView = () => {}; } });
const w = dom.window, d = w.document;
await new Promise((r) => d.addEventListener("DOMContentLoaded", r));
await new Promise((r) => setTimeout(r, 800));
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
let fails = 0;
function expect(cond, msg) { console.log((cond ? "PASS " : "FAIL ") + msg); if (!cond) fails++; }

for (const [sample, want] of [["electricity", "Likely scam"], ["arrest", "Likely scam"], ["disguised", "Likely scam"], ["otp", "No scam signs found"]]) {
  d.querySelector(`[data-sample="${sample}"]`).click();
  await sleep(700);
  const label = d.querySelector(".verdict-label")?.textContent;
  const marks = d.querySelectorAll(".message-view mark").length;
  const ev = d.querySelectorAll(".evidence li").length;
  expect(label === want, `${sample}: verdict "${label}", ${marks} highlights, ${ev} evidence rows`);
  if (want === "Likely scam") expect(marks > 0, `${sample}: highlights shown`);
}
// XSS: message text must render as text, never as HTML
d.querySelector("#message").value = '<img src=x onerror="window.pwned=1"> your account will be blocked today, share OTP';
d.querySelector("#form").dispatchEvent(new w.Event("submit", { cancelable: true }));
await sleep(700);
expect(!d.querySelector(".message-view img") && !w.pwned, "message HTML is shown as text, not run");
// Hindi switch
d.querySelector('[data-lang="hi"]').click();
await sleep(100);
expect(d.querySelector(".verdict-label").textContent === "यह ठगी लगती है", "Hindi verdict: " + d.querySelector(".verdict-label").textContent);
expect(d.querySelector("h1").textContent.startsWith("किसी"), "Hindi heading");
// empty message
d.querySelector('[data-lang="en"]').click();
d.querySelector("#message").value = "";
d.querySelector("#form").dispatchEvent(new w.Event("submit", { cancelable: true }));
await sleep(100);
expect(!d.querySelector("#message-error").hidden, "empty message shows an error under the field");
// Emoji before a flagged word: highlight must cover whole characters
d.querySelector("#message").value = "🎉🎉🎁🎁 Congratulations! You have won 25 lakh in KBC lottery. Pay processing fee now";
d.querySelector("#form").dispatchEvent(new w.Event("submit", { cancelable: true }));
await sleep(700);
const marks = [...d.querySelectorAll(".message-view mark")].map((m) => m.textContent);
expect(marks.some((m) => m.startsWith("Congratulations")) && !marks.some((m) => /[\uD800-\uDFFF]/.test(m) && !/\p{Extended_Pictographic}/u.test(m)), "emoji message highlights whole words: " + JSON.stringify(marks.slice(0, 3)));
// Tap a highlight -> its reason is outlined
d.querySelector(".message-view mark").click();
expect(d.querySelectorAll(".evidence li.active").length >= 1, "tapping a highlight outlines its reason");
// Seen before: a known scam campaign shows who reported it
d.querySelector("#message").value = "Dear Customer, Your SBI bank documents have expired, please update now or your account will be blocked.";
d.querySelector("#form").dispatchEvent(new w.Event("submit", { cancelable: true }));
await sleep(1500);
expect(!d.querySelector(".seen-block").hidden && d.querySelector(".seen a")?.href.startsWith("https://"), "seen before shows a reported source: " + (d.querySelector(".seen")?.textContent || "").slice(0, 80));
// Try to fool Satark: the attacker's rewrites show as a list
d.querySelector(".rt-run").click();
await sleep(4000);
expect(d.querySelectorAll(".rt-steps li").length >= 1 && !d.querySelector(".rt-result").hidden, "try to fool shows rewrites: " + (d.querySelector(".rt-result")?.textContent || "").slice(0, 60));
// Share sheet fragment
process.exit(fails ? 1 : 0);
