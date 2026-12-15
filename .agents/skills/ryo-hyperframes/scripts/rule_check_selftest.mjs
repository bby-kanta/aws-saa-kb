#!/usr/bin/env node
// rule_check.mjs の動作確認: 実在のシーン（.cam と .v-hl があるもの）を1つ選び、壊した写しを並べた小さなプロジェクトを一時フォルダに作って、
// それぞれ期待した規則で落ちること、壊していない写しと注釈カードは落ちないことを確かめる。元のプロジェクトは書き換えない。
// Usage: node rule_check_selftest.mjs <projectDir> <sceneId>   （例: videos/video04-vpc-network-basics/project q02d1）
// Exit: 0 = すべて期待どおり、1 = 期待と違う、2 = 実行できない。
import { readFileSync, writeFileSync, mkdirSync, mkdtempSync, symlinkSync, rmSync, readdirSync, existsSync, copyFileSync } from "node:fs";
import { join, resolve, dirname } from "node:path";
import { tmpdir } from "node:os";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const [projArg, sceneId] = process.argv.slice(2);
if (!projArg || !sceneId) { console.error("usage: node rule_check_selftest.mjs <projectDir> <sceneId>"); process.exit(2); }
const proj = resolve(projArg);
const here = dirname(fileURLToPath(import.meta.url));
const index = readFileSync(join(proj, "index.html"), "utf8");
const scene = index.match(new RegExp('<div id="' + sceneId + '"[^>]*data-duration="([0-9.]+)"'));
if (!scene) { console.error("scene " + sceneId + " not found in index.html"); process.exit(2); }
const dur = Number(scene[1]);
const src = readFileSync(join(proj, "compositions", sceneId + ".html"), "utf8");
const camId = (src.match(/class="cam" id="([^"]+)"/) || [])[1];
const hlIds = [...src.matchAll(/class="v-hl[^"]*" id="([^"]+)"/g)].map((m) => m[1]);
if (!camId || !hlIds.length) { console.error("scene " + sceneId + " has no .cam with .v-hl"); process.exit(2); }

const lines = src.split("\n");
const camMoves = lines.map((l, i) => [l, i]).filter(([l]) => l.includes('tl.to("#' + camId + '"') && l.includes("camP("));
if (camMoves.length < 2) { console.error("scene " + sceneId + " needs a zoom-in and a zoom-out tl.to on #" + camId); process.exit(2); }
const edit = (f) => { const ls = [...lines]; f(ls); return ls.join("\n"); };
const addToRoot = (html, el) => html.replace(/(<div id="root"[^>]*>)/, "$1" + el);

const variants = [
  { name: "unchanged", expect: [], html: src },
  { name: "highlight removed", expect: ["zoom_without_highlight"],
    html: edit((ls) => { for (let i = 0; i < ls.length; i++) if (hlIds.some((h) => ls[i].includes('"#' + h + '"') && ls[i].includes("tl."))) ls[i] = ""; }) },
  { name: "fast camera move", expect: ["camera_move_too_fast"],
    html: edit((ls) => { const i = camMoves[0][1]; ls[i] = ls[i].replace(/duration:\s*[0-9.]+/, "duration: 0.5"); }) },
  { name: "zoom over 2x", expect: ["zoom_over_2x"],
    html: edit((ls) => { const i = camMoves[0][1]; ls[i] = ls[i].replace(/camP\(\[\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+),\s*([0-9.]+)\]/, (_, x, y, w, h) => "camP([" + x + ", " + y + ", " + Math.round(w / 4) + ", " + Math.round(h / 4) + "]"); }) },
  { name: "no zoom-out", expect: ["zoom_at_scene_end"],
    html: edit((ls) => { ls[camMoves[camMoves.length - 1][1]] = ""; }) },
  { name: "summary card beside figure", expect: ["summary_card_beside_figure"],
    html: addToRoot(src, '<div class="k-card" style="position:absolute;left:100px;top:160px;width:600px;height:100px;font-size:30px;z-index:50">要約</div>') },
  { name: "annotation card", expect: [],
    html: addToRoot(src, '<div class="k-card" data-annotation-for="#' + camId + '" style="position:absolute;left:100px;top:160px;width:600px;height:100px;font-size:30px;z-index:50">注釈</div>') },
  { name: "small text", expect: ["text_below_23px"],
    html: addToRoot(src, '<div style="position:absolute;left:100px;top:300px;font-size:20px;z-index:50">小さい文字</div>') },
];

const tmp = mkdtempSync(join(tmpdir(), "hf-rule-selftest-"));
let code = 0;
try {
  const p = join(tmp, "project");
  mkdirSync(join(p, "compositions"), { recursive: true });
  mkdirSync(join(p, "assets"));
  for (const a of readdirSync(join(proj, "assets"))) symlinkSync(resolve(proj, "assets", a), join(p, "assets", a));
  if (existsSync(join(proj, "package.json"))) copyFileSync(join(proj, "package.json"), join(p, "package.json"));
  for (const f of readdirSync(proj)) if (f.endsWith(".json") && f !== "package.json") copyFileSync(join(proj, f), join(p, f));
  const head = index.slice(0, index.indexOf('<div id="bg"></div>') + '<div id="bg"></div>'.length)
    .replace(/(<div id="root"[^>]*data-duration=")[0-9.]+/, "$1" + (dur * variants.length).toFixed(3));
  let divs = "";
  variants.forEach((v, i) => {
    const id = "v" + i;
    writeFileSync(join(p, "compositions", id + ".html"), v.html.split(sceneId).join(id));
    divs += `\n      <div id="${id}" data-composition-id="${id}" data-composition-src="compositions/${id}.html" data-start="${(dur * i).toFixed(3)}" data-duration="${dur}" data-track-index="1" data-width="1920" data-height="1080" style="z-index:10"></div>`;
  });
  writeFileSync(join(p, "index.html"), head + divs + `\n    </div>\n    <script>\n      window.__timelines = window.__timelines || {};\n      const tl = gsap.timeline({ paused: true });\n      tl.to({}, { duration: ${(dur * variants.length).toFixed(3)} }, 0);\n      window.__timelines["main"] = tl;\n    </script>\n  </body>\n</html>\n`);
  const res = spawnSync("node", [join(here, "rule_check.mjs"), p], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
  if (res.status === 2 || res.error) { console.error("rule_check could not run: " + (res.stderr || res.error)); process.exit(2); }
  const found = {};
  for (const l of res.stdout.split("\n")) {
    const m = l.match(/^ERROR (\S+) scene=(v\d+)/);
    if (m) (found[m[2]] ||= new Set()).add(m[1]);
  }
  variants.forEach((v, i) => {
    const got = [...(found["v" + i] || [])].sort();
    const ok = v.expect.length ? v.expect.every((k) => got.includes(k)) : got.length === 0;
    if (!ok) code = 1;
    console.log((ok ? "OK  " : "NG  ") + v.name + ": want " + (v.expect.join(",") || "none") + ", got " + (got.join(",") || "none"));
  });
} finally {
  if (process.env.RULE_SELFTEST_KEEP) console.error("kept " + tmp); else rmSync(tmp, { recursive: true, force: true });
}
console.log(code ? "rule_check selftest: unexpected results" : "rule_check selftest: all as expected");
process.exit(code);
