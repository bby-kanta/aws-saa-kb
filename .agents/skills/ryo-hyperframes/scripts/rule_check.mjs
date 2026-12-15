#!/usr/bin/env node
// HyperFrames の画面ルール検査: ズームと強調枠、要約カード、文字サイズ（diagram-rules.md の［機械：rule_check］）。
// なぜ: これまで box 側の描画前チェック（R12〜R14・R17・R18）でしか見ていなかったため、実装担当が push 前に確かめられず、
// video04 では R13 の FAIL で修正依頼が1往復増えた。push 前に同じ観点を手元で落とせるようにする。
// やり方: overflow_check と同じく index.html の一時コピーにプローブを差し込み、hyperframes check のレイアウト監査の各サンプルで画面を測る。
//   - .cam（カメラ）があるシーンは 0.25 秒ごと、それ以外は中間と終わりの手前を測る。
//   - zoom はカメラの拡大率 ÷ 図全体が収まる拡大率（camP の全体表示が 1.0）。
// 規則（エラー）:
//   zoom_over_2x           ズームが 2 倍を超えている
//   zoom_without_highlight ズームが 1.2 倍を超えている間に、同じ .cam の .v-hl が不透明度 0.5 以上で見えていない（図パネルのフェードアウトで消えた場合も含む）
//   zoom_at_scene_end      シーンの終わりの手前で、ズームが全体（1倍）に戻っていない
//   camera_move_too_fast   .cam を動かす tl.to / tl.fromTo の duration が 0.8 秒未満（compositions/*.html の静的検査）
//   summary_card_beside_figure  .k-card と .v-panel が同時に見えている（どちらも不透明度 0.8 以上。入れ替えのクロスフェードは対象外）。図の一部を直接説明する注釈カードは data-annotation-for="<対象のセレクタ>" を付ければ対象外
//   text_below_23px        .src 以外の文字の font-size が 23px 未満（SVG 内の文字は対象外。目視で確かめる）
// Usage: node rule_check.mjs [projectDir]   (projectDir = index.html と compositions/ があるフォルダ。既定: cwd)
// Exit: 0 = 指摘なし、1 = 指摘あり、2 = 実行できない。プロジェクトは書き換えない（一時コピーで動かす）。
import { readFileSync, writeFileSync, readdirSync, mkdirSync, cpSync, symlinkSync, rmSync, mkdtempSync, existsSync, lstatSync } from "node:fs";
import { join, resolve } from "node:path";
import { tmpdir } from "node:os";
import { spawnSync } from "node:child_process";

const TAG = "rule_check:";
const MIN_FONT = 23, ZOOM_HL = 1.2, ZOOM_MAX = 2.0, MIN_MOVE = 0.8, STEP = 0.25;
const PROBE = `(() => {
  const TAG = ${JSON.stringify(TAG)}, MIN_FONT = ${MIN_FONT}, ZOOM_HL = ${ZOOM_HL}, ZOOM_MAX = ${ZOOM_MAX};
  const r3 = (x) => Math.round(x * 1000) / 1000;
  const sel = (el) => {
    const parts = [];
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      if (n.id) { parts.unshift("#" + CSS.escape(n.id)); break; }
      const same = n.parentElement ? [...n.parentElement.children].filter((c) => c.tagName === n.tagName) : [n];
      parts.unshift(n.tagName.toLowerCase() + (same.length > 1 ? ":nth-of-type(" + (same.indexOf(n) + 1) + ")" : ""));
    }
    return parts.join(" > ");
  };
  // 祖先を含めた実際の不透明度。display:none / visibility:hidden なら 0
  const eff = (el) => {
    let o = 1;
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.display === "none" || cs.visibility === "hidden") return 0;
      o *= parseFloat(cs.opacity);
    }
    return o;
  };
  const active = (el) => {
    for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
      const cs = getComputedStyle(n);
      if (cs.display === "none" || cs.visibility === "hidden") return false;
    }
    return true;
  };
  const sceneId = (el) => { const h = el.closest("[data-composition-id]"); return h ? h.getAttribute("data-composition-id") : "?"; };
  const zoomOf = (cam) => {
    const img = cam.querySelector("img"), panel = cam.parentElement;
    if (!img || !panel || !img.offsetWidth || !img.offsetHeight) return null;
    const m = getComputedStyle(cam).transform;
    let s = 1;
    if (m && m !== "none") { const v = m.match(/matrix\\(([^)]+)\\)/); if (v) { const p = v[1].split(",").map(Number); s = Math.hypot(p[0], p[1]); } }
    const full = Math.min(panel.clientWidth / img.offsetWidth, panel.clientHeight / img.offsetHeight);
    return full > 0 ? s / full : null;
  };
  // check は同じ code とセレクタの指摘を 1 件にまとめるので、規則ごとにセレクタを分ける（Node 側で "規則|" を外す）
  const F = (kind, time, el, extra) => ({ code: "text_box_overflow", severity: "error", time, selector: kind + "|" + (el ? sel(el) : "body"),
    message: TAG + kind + " " + sceneId(el || document.body) + " " + (extra || ""), rect: { left: 0, top: 0, right: 1, bottom: 1, width: 1, height: 1 } });
  function probe(time) {
    const out = [];
    const t = r3(time);
    // ズームと強調枠
    for (const cam of document.querySelectorAll(".cam")) {
      if (!active(cam)) continue;
      const z = zoomOf(cam);
      if (z == null) continue;
      const zs = (Math.round(z * 100) / 100).toFixed(2);
      if (z > ZOOM_MAX + 0.02) out.push(F("zoom_over_2x", t, cam, "zoom=" + zs));
      if (z > ZOOM_HL + 0.005) {
        const hl = [...cam.querySelectorAll(".v-hl")].map(eff);
        if (!hl.some((o) => o >= 0.5)) out.push(F("zoom_without_highlight", t, cam, "zoom=" + zs + " v-hl=" + (hl.length ? Math.max(...hl).toFixed(2) : "none")));
      }
      if (z > 1.05) out.push(F("zoom_state", t, cam, "zoom=" + zs));  // シーン終わりの判定は Node 側（ページ内の時刻は要求した時刻と一致しないことがある）
    }
    // 図の横の要約カード
    const panels = [...document.querySelectorAll(".v-panel")].filter((p) => eff(p) >= 0.8);
    if (panels.length) {
      for (const card of document.querySelectorAll(".k-card")) {
        if (card.hasAttribute("data-annotation-for") || eff(card) < 0.8) continue;
        const sc = card.closest("[data-composition-id]");
        const fig = panels.find((p) => p.closest("[data-composition-id]") === sc);
        if (fig) out.push(F("summary_card_beside_figure", t, card, "figure=" + sel(fig)));
      }
    }
    // 文字サイズ
    const seen = new Set();
    const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
    for (let n = walker.nextNode(); n; n = walker.nextNode()) {
      if (!n.nodeValue.trim()) continue;
      const el = n.parentElement;
      if (!el || seen.has(el) || el.closest("script,style,template,svg,.src")) continue;
      seen.add(el);
      if (eff(el) < 0.01) continue;
      const fs = parseFloat(getComputedStyle(el).fontSize);
      if (fs < MIN_FONT - 0.01) out.push(F("text_below_23px", t, el, fs + "px \\"" + n.nodeValue.trim().slice(0, 20) + "\\""));
    }
    out.push({ code: "text_box_overflow", severity: "info", time, selector: "body", message: TAG + "sentinel " + t, rect: { left: 0, top: 0, right: 1, bottom: 1, width: 1, height: 1 } });
    return out;
  }
  let audit;
  Object.defineProperty(window, "__hyperframesLayoutAudit", { configurable: true, get: () => audit,
    set(orig) { audit = function (options) { const base = orig.apply(this, arguments); let extra;
      try { extra = probe(options && options.time); } catch (err) { extra = [{ code: "text_box_overflow", severity: "error", time: options && options.time, selector: "body", message: TAG + "probe_failed " + err, rect: { left: 0, top: 0, right: 1, bottom: 1, width: 1, height: 1 } }]; }
      return (Array.isArray(base) ? base : []).concat(extra); }; } });
})();`;

const proj = resolve(process.argv[2] || ".");
const fail = (m) => { console.error("rule_check: " + m); process.exit(2); };
if (!existsSync(join(proj, "index.html"))) fail("index.html not found in " + proj);

const r3 = (x) => Math.round(x * 1000) / 1000;
const html = readFileSync(join(proj, "index.html"), "utf8");
const scenes = [];
for (const m of html.matchAll(/<div\b[^>]*\bdata-composition-src=[^>]*>/g)) {
  const a = (k) => (m[0].match(new RegExp("\\b" + k + '="([^"]*)"')) || [])[1];
  const start = Number(a("data-start")), dur = Number(a("data-duration"));
  if (Number.isFinite(start) && dur > 0) scenes.push({ id: a("data-composition-id") || a("id"), src: a("data-composition-src"), start, end: start + dur });
}
if (!scenes.length) fail("no scenes (data-composition-src with data-start/data-duration) in index.html");

// 静的検査（カメラの移動時間）とサンプル時刻
const errors = [];
const times = new Set(), ends = new Set();
for (const s of scenes) {
  const file = s.src ? join(proj, s.src) : null;
  const src = file && existsSync(file) ? readFileSync(file, "utf8") : "";
  const cams = [...src.matchAll(/class="cam"[^>]*\bid="([^"]+)"|id="([^"]+)"[^>]*class="cam"/g)].map((m) => m[1] || m[2]);
  for (const id of cams) {
    const re = new RegExp('tl\\.(?:to|fromTo)\\(\\s*["\']#' + id.replace(/[-]/g, "\\-") + '["\'][^;]*?duration:\\s*([0-9.]+)', "g");
    for (const m of src.matchAll(re)) if (Number(m[1]) < MIN_MOVE - 1e-9)
      errors.push({ kind: "camera_move_too_fast", scene: s.id, selector: "#" + id, range: "", info: "duration=" + m[1] + "s" });
  }
  const len = s.end - s.start;
  if (cams.length) for (let t = s.start + 0.05; t < s.end - 0.05; t += STEP) times.add(r3(t));
  else { times.add(r3((s.start + s.end) / 2)); times.add(r3(s.end - Math.min(0.5, len * 0.1))); }
  const e = r3(s.end - Math.min(0.1, len * 0.05));
  times.add(e); ends.add(e);
}
const sorted = [...times].sort((a, b) => a - b);
const sceneAt = (t) => scenes.find((s) => t >= s.start && t < s.end)?.id ?? "?";

let ver = "0.10.15";
try {
  const pkg = JSON.parse(readFileSync(join(proj, "package.json"), "utf8"));
  for (const v of Object.values(pkg.scripts || {})) { const m = String(v).match(/hyperframes@([\d.]+)/); if (m) { ver = m[1]; break; } }
} catch {}

const tmp = mkdtempSync(join(tmpdir(), "hf-rule-"));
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
  const inject = "<script>" + PROBE + "</script>";
  writeFileSync(join(shadow, "index.html"), page.replace(/<head[^>]*>/i, (m) => m + inject));
  const args = ["--yes", "hyperframes@" + ver, "check", "--json", "--no-cache", "--no-craft", "--no-contrast",
    "--max-issues", "1000000", "--at", sorted.join(",")];
  res = spawnSync("npx", args, { cwd: shadow, encoding: "utf8", maxBuffer: 512 * 1024 * 1024, timeout: 60 * 60 * 1000 });
} finally {
  rmSync(tmp, { recursive: true, force: true });
}
if (res.error) fail("npx hyperframes check failed to start: " + res.error.message);
let d;
try { d = JSON.parse(res.stdout.slice(res.stdout.indexOf("{"))); }
catch { fail("could not read check JSON (exit " + res.status + "): " + (res.stderr || res.stdout).trim().split("\n").slice(-5).join(" | ")); }
const layout = d.layout || {};
if (layout.truncated) fail("check truncated its findings");

// 同じ (規則, シーン, 要素) の指摘は、連続する時刻を 1 行にまとめる
const seen = new Set(), groups = new Map();
for (const f of layout.findings || []) {
  const msg = String(f.message || "");
  if (!msg.startsWith(TAG)) continue;
  const ts = f.times?.length ? f.times : [f.time];
  if (msg.startsWith(TAG + "sentinel")) { for (const t of ts) seen.add(r3(t)); continue; }
  if (msg.startsWith(TAG + "probe_failed")) fail("probe failed in the page: " + msg);
  let [kind, , ...rest] = msg.slice(TAG.length).split(" ");
  for (const t0 of ts) {
    const t = r3(t0), scene = sceneAt(t);
    if (kind === "zoom_state" || kind === "zoom_at_scene_end") { if (!ends.has(t)) continue; kind = "zoom_at_scene_end"; }
    const selector = String(f.selector).replace(/^[a-z_0-9]+\|/, "");
    const key = kind + "|" + scene + "|" + selector;
    const g = groups.get(key) || { kind, scene, selector, times: [], info: rest.join(" ") };
    g.times.push(t);
    groups.set(key, g);
  }
}
const missing = sorted.filter((t) => !seen.has(t));
if (missing.length) fail("probe did not run at " + missing.length + "/" + sorted.length + " samples (hyperframes@" + ver + " internals changed?), e.g. t=" + missing.slice(0, 3).join(","));

const sceneStart = Object.fromEntries(scenes.map((s) => [s.id, s.start]));
for (const g of groups.values()) {
  const ts = [...new Set(g.times)].sort((a, b) => a - b);
  const runs = [];
  for (const t of ts) {
    const last = runs[runs.length - 1];
    if (last && t - last[1] <= STEP + 0.01) last[1] = t; else runs.push([t, t]);
  }
  const off = sceneStart[g.scene] ?? 0;
  const range = runs.map(([a, b]) => (a === b ? (a - off).toFixed(2) : (a - off).toFixed(2) + "〜" + (b - off).toFixed(2)) + "s").join(", ");
  errors.push({ kind: g.kind, scene: g.scene, selector: g.selector, range, info: g.info });
}
errors.sort((a, b) => a.scene.localeCompare(b.scene) || a.kind.localeCompare(b.kind));
for (const e of errors) console.log("ERROR " + e.kind + " scene=" + e.scene + " " + e.selector + (e.range ? " シーン内 " + e.range : "") + (e.info ? " (" + e.info + ")" : ""));
console.log("rule_check: " + scenes.length + " scenes, " + sorted.length + " samples, " + errors.length + " errors (hyperframes@" + ver + ")");
process.exit(errors.length ? 1 : 0);
