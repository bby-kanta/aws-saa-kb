#!/usr/bin/env node
// HyperFrames overflow check: text sticking out of its box, overlapping content, and content off the 1920x1080 frame.
// Why: plain "hyperframes check" samples only 9 moments across the whole video, demotes a finding seen at one sample
// to "info", and lets text run up to 0.2em past the box's outer edge (onto the border). Video04's right-rail cards
// slipped through. This runs check's layout audit at every scene's middle and just before its end (all elements shown),
// adds a probe for text outside its box's inner edge and same-kind sibling boxes overlapping, and fails on any finding.
// Usage: node overflow_check.mjs [projectDir]   (projectDir = folder with index.html; default: cwd)
// Exit: 0 = no findings, 1 = findings, 2 = could not run. The project folder is not modified (runs in a temp copy).
import { readFileSync, writeFileSync, readdirSync, mkdirSync, cpSync, symlinkSync, rmSync, mkdtempSync, existsSync, lstatSync } from "node:fs";
import { join, resolve } from "node:path";
import { tmpdir } from "node:os";
import { spawnSync } from "node:child_process";

const CODES = new Set(["text_box_overflow", "clipped_text", "content_overlap", "canvas_overflow"]);
const TAG = "overflow_check:";
const PROBE = "(() => {\n  // overflow_check probe: injected into a temp copy of index.html. Wraps the layout audit hyperframes check\n  // runs at each sample, and adds findings for text outside the inner edge of its box and same-kind sibling boxes overlapping.\n  const TOL = 2, TAG = \"overflow_check:\";\n  const r2 = (x) => Math.round(x * 100) / 100;\n  const isBox = (el, cs) => {\n    if (cs.display === \"inline\" || cs.display === \"contents\") return false;\n    const bw = [\"Top\", \"Right\", \"Bottom\", \"Left\"].some((s) => parseFloat(cs[\"border\" + s + \"Width\"]) > 0 && cs[\"border\" + s + \"Style\"] !== \"none\");\n    const bg = cs.backgroundColor !== \"rgba(0, 0, 0, 0)\" && cs.backgroundColor !== \"transparent\";\n    return bw || bg || cs.backgroundImage !== \"none\";\n  };\n  const shown = (el) => el.checkVisibility ? el.checkVisibility({ opacityProperty: true, visibilityProperty: true }) : true;\n  const sel = (el) => {\n    const parts = [];\n    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {\n      if (n.id) { parts.unshift(\"#\" + CSS.escape(n.id)); break; }\n      const same = n.parentElement ? [...n.parentElement.children].filter((c) => c.tagName === n.tagName) : [n];\n      parts.unshift(n.tagName.toLowerCase() + (same.length > 1 ? \":nth-of-type(\" + (same.indexOf(n) + 1) + \")\" : \"\"));\n    }\n    return parts.join(\" > \");\n  };\n  const rectOf = (r) => ({ left: r2(r.left), top: r2(r.top), right: r2(r.right), bottom: r2(r.bottom), width: r2(r.width), height: r2(r.height) });\n  function probe(time) {\n    const out = [];\n    const boxOf = new Map();\n    const nearestBox = (el) => {\n      for (let n = el; n && n !== document.body; n = n.parentElement) {\n        if (boxOf.has(n)) return boxOf.get(n);\n        const cs = getComputedStyle(n);\n        if (n.closest(\"svg\")) return null;\n        if (isBox(n, cs)) { boxOf.set(n, n); return n; }\n      }\n      return null;\n    };\n    // (a) text outside the inner (padding) edge of its nearest visual box\n    const texts = new Map();\n    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);\n    for (let t = walker.nextNode(); t; t = walker.nextNode()) {\n      if (!t.nodeValue.trim()) continue;\n      const el = t.parentElement;\n      if (!el || el.closest(\"script,style,template,svg\") || !shown(el)) continue;\n      const box = nearestBox(el);\n      if (!box) continue;\n      const range = document.createRange(); range.selectNodeContents(t);\n      for (const r of range.getClientRects()) {\n        if (r.width < 1 || r.height < 1) continue;\n        const e = texts.get(box) || { l: Infinity, t: Infinity, r: -Infinity, b: -Infinity, text: \"\" };\n        e.l = Math.min(e.l, r.left); e.t = Math.min(e.t, r.top); e.r = Math.max(e.r, r.right); e.b = Math.max(e.b, r.bottom);\n        texts.set(box, e);\n      }\n      const e = texts.get(box); if (e && e.text.length < 60) e.text += t.nodeValue.trim();\n    }\n    for (const [box, e] of texts) {\n      const cs = getComputedStyle(box), br = box.getBoundingClientRect();\n      const inner = { left: br.left + parseFloat(cs.borderLeftWidth), right: br.right - parseFloat(cs.borderRightWidth),\n        top: br.top + parseFloat(cs.borderTopWidth), bottom: br.bottom - parseFloat(cs.borderBottomWidth) };\n      const ov = {};\n      if (inner.left - e.l > TOL) ov.left = r2(inner.left - e.l);\n      if (e.r - inner.right > TOL) ov.right = r2(e.r - inner.right);\n      if (inner.top - e.t > TOL) ov.top = r2(inner.top - e.t);\n      if (e.b - inner.bottom > TOL) ov.bottom = r2(e.b - inner.bottom);\n      if (!Object.keys(ov).length) continue;\n      out.push({ code: \"text_box_overflow\", severity: \"error\", time, selector: sel(box), containerSelector: sel(box),\n        message: TAG + \"text_outside_box\", text: e.text.slice(0, 60), overflow: ov,\n        rect: rectOf({ left: e.l, top: e.t, right: e.r, bottom: e.b, width: e.r - e.l, height: e.b - e.t }), containerRect: rectOf(br) });\n    }\n    // (b) sibling boxes of the same kind (same first class) that both hold text and overlap\n    const boxes = [...texts.keys()];\n    for (let i = 0; i < boxes.length; i++) for (let j = i + 1; j < boxes.length; j++) {\n      const a = boxes[i], b = boxes[j];\n      if (a.parentElement !== b.parentElement || !a.classList[0] || a.classList[0] !== b.classList[0]) continue;\n      const ra = a.getBoundingClientRect(), rb = b.getBoundingClientRect();\n      const w = Math.min(ra.right, rb.right) - Math.max(ra.left, rb.left), h = Math.min(ra.bottom, rb.bottom) - Math.max(ra.top, rb.top);\n      if (w > TOL && h > TOL) out.push({ code: \"content_overlap\", severity: \"error\", time, selector: sel(a), containerSelector: sel(b),\n        message: TAG + \"box_overlap \" + Math.round(w) + \"x\" + Math.round(h) + \"px\", rect: rectOf(ra), containerRect: rectOf(rb) });\n    }\n    out.push({ code: \"text_box_overflow\", severity: \"info\", time, selector: \"body\", message: TAG + \"sentinel \" + time,\n      rect: { left: 0, top: 0, right: 1, bottom: 1, width: 1, height: 1 } });\n    return out;\n  }\n  let audit;\n  Object.defineProperty(window, \"__hyperframesLayoutAudit\", { configurable: true, get: () => audit,\n    set(orig) { audit = function (options) { const base = orig.apply(this, arguments); let extra;\n      try { extra = probe(options && options.time); } catch (err) { extra = [{ code: \"text_box_overflow\", severity: \"error\", time: options && options.time, selector: \"body\", message: TAG + \"probe_failed \" + err, rect: { left: 0, top: 0, right: 1, bottom: 1, width: 1, height: 1 } }]; }\n      return (Array.isArray(base) ? base : []).concat(extra); }; } });\n})();";
const proj = resolve(process.argv[2] || ".");
const fail = (m) => { console.error("overflow_check: " + m); process.exit(2); };
if (!existsSync(join(proj, "index.html"))) fail("index.html not found in " + proj);

const html = readFileSync(join(proj, "index.html"), "utf8");
const scenes = [];
for (const m of html.matchAll(/<div\b[^>]*\bdata-composition-src=[^>]*>/g)) {
  const a = (k) => (m[0].match(new RegExp("\\b" + k + '="([^"]*)"')) || [])[1];
  const start = Number(a("data-start")), dur = Number(a("data-duration"));
  if (Number.isFinite(start) && dur > 0) scenes.push({ id: a("data-composition-id") || a("id"), start, end: start + dur });
}
if (!scenes.length) fail("no scenes (data-composition-src with data-start/data-duration) in index.html");
const r3 = (x) => Math.round(x * 1000) / 1000;
const times = scenes.flatMap((s) => [r3((s.start + s.end) / 2), r3(s.end - Math.min(0.5, (s.end - s.start) * 0.1))]);
const sceneAt = (t) => scenes.find((s) => t >= s.start && t < s.end)?.id ?? "?";

let ver = "0.10.15";
try {
  const pkg = JSON.parse(readFileSync(join(proj, "package.json"), "utf8"));
  for (const v of Object.values(pkg.scripts || {})) { const m = String(v).match(/hyperframes@([\d.]+)/); if (m) { ver = m[1]; break; } }
} catch {}

// Temp copy: sources copied, assets/* symlinked (check writes .hyperframes/ and needs real index.html).
const tmp = mkdtempSync(join(tmpdir(), "hf-overflow-"));
const shadow = join(tmp, "project");
mkdirSync(shadow);
let res;
try {
  for (const f of readdirSync(proj)) {
    if (f === ".hyperframes" || f === "node_modules") continue;
    const p = join(proj, f), st = lstatSync(p);
    if (f === "assets" && st.isDirectory()) {
      mkdirSync(join(shadow, "assets"));
      for (const a of readdirSync(p)) symlinkSync(resolve(p, a), join(shadow, "assets", a));
    } else cpSync(p, join(shadow, f), { recursive: true, verbatimSymlinks: true });
  }
  const page = readFileSync(join(shadow, "index.html"), "utf8");
  if (!/<head[^>]*>/i.test(page)) fail("no <head> in index.html");
  writeFileSync(join(shadow, "index.html"), page.replace(/<head[^>]*>/i, (m) => m + "<script>" + PROBE + "</script>"));
  const args = ["--yes", "hyperframes@" + ver, "check", "--json", "--no-cache", "--no-craft", "--no-contrast",
    "--max-issues", "100000", "--at", times.join(",")];
  res = spawnSync("npx", args, { cwd: shadow, encoding: "utf8", maxBuffer: 256 * 1024 * 1024, timeout: 30 * 60 * 1000 });
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
if (res.error) fail("npx hyperframes check failed to start: " + res.error.message);
let d;
try { d = JSON.parse(res.stdout.slice(res.stdout.indexOf("{"))); }
catch { fail("could not read check JSON (exit " + res.status + "): " + (res.stderr || res.stdout).trim().split("\n").slice(-5).join(" | ")); }
const layout = d.layout || {};
if (layout.truncated) fail("check truncated its findings");
const seen = new Set(), hits = [], keys = new Set();
for (const f of layout.findings || []) {
  const msg = String(f.message || "");
  const ts = f.times?.length ? f.times : [f.time];
  if (msg.startsWith(TAG + "sentinel")) { for (const t of ts) seen.add(r3(t)); continue; }
  if (msg.startsWith(TAG + "probe_failed")) fail("probe failed in the page: " + msg);
  if (!CODES.has(f.code)) continue;
  const kind = msg.startsWith(TAG) ? msg.slice(TAG.length).split(" ")[0] : f.code;
  const size = msg.startsWith(TAG + "box_overlap ") ? "overlap " + msg.split(" ")[1] : "";
  for (const t of ts) {
    const key = kind + "|" + r3(t) + "|" + (f.containerSelector || "") + "|" + (msg.startsWith(TAG) ? f.selector : f.selector.split(" > ")[0]);
    if (keys.has(key)) continue;
    keys.add(key);
    hits.push({ ...f, kind, size, t: r3(t) });
  }
}
const missing = times.filter((t) => !seen.has(t));
if (missing.length) fail("probe did not run at " + missing.length + "/" + times.length + " samples (hyperframes@" + ver + " internals changed?), e.g. t=" + missing.slice(0, 3).join(","));
hits.sort((a, b) => a.t - b.t || String(a.selector).localeCompare(String(b.selector)));
const fmt = (o) => o ? Object.entries(o).filter(([, v]) => typeof v === "number").map(([k, v]) => k + " " + v + "px").join(", ") : "";
for (const h of hits) {
  const other = h.containerSelector && h.containerSelector !== h.selector ? (h.kind.includes("overlap") ? " vs " : " in ") + h.containerSelector : "";
  const text = h.text ? '  "' + String(h.text).replace(/\s+/g, " ").slice(0, 30) + '"' : "";
  console.log("ERROR " + h.kind + " scene=" + sceneAt(h.t) + " t=" + h.t + "s " + h.selector + other + " (" + (h.size || fmt(h.overflow)) + ")" + text);
}
console.log("overflow_check: " + scenes.length + " scenes, " + times.length + " samples, " + hits.length + " errors (hyperframes@" + ver + ")");
process.exit(hits.length ? 1 : 0);
