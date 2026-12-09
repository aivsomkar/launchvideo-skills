#!/usr/bin/env node
// Capture a running app at film resolution, without resizing its window or needing screen-recording permission.
// Works on any Chromium surface that exposes a debugging port: an Electron app started with
// --remote-debugging-port=9333, or Chrome started the same way with your web app open.
//
//   node capture_app.mjs --port 9333 --out ./cap --match "/"            # one full frame + outlines
//   node capture_app.mjs --port 9333 --out ./cap --type "How did it go?" --input "textarea"
//
// Needs playwright-core (npm i playwright-core). It only reads the page: no clicks except focusing --input.
import { chromium } from "playwright-core";
import fs from "node:fs";

const arg = (k, d) => { const i = process.argv.indexOf("--" + k); return i > 0 ? process.argv[i + 1] : d; };
const PORT = arg("port", "9333"), OUT = arg("out", "./cap"), MATCH = arg("match", ""), TEXT = arg("type", ""), INPUT = arg("input", "textarea");
const W = +arg("width", 1440), H = +arg("height", 900), DSF = +arg("density", 4), MACRO = +arg("macro-density", 10);
fs.mkdirSync(OUT + "/type", { recursive: true });

const browser = await chromium.connectOverCDP(`http://127.0.0.1:${PORT}`);
const pages = browser.contexts().flatMap((c) => c.pages());
console.log("targets:", pages.map((p) => p.url()).join(" | "));
const page = pages.find((p) => p.url().includes(MATCH)) ?? pages[0];
const cdp = await page.context().newCDPSession(page);
// Emulating the metrics re-lays the page out at W x H and renders it at DSF: the real window does not change.
const metrics = (dsf) => cdp.send("Emulation.setDeviceMetricsOverride", { width: W, height: H, deviceScaleFactor: dsf, mobile: false });
const shot = async (name, clip) => {
  const { data } = await cdp.send("Page.captureScreenshot", { format: "png", ...(clip ? { clip: { ...clip, scale: 1 } } : {}) });
  fs.writeFileSync(`${OUT}/${name}.png`, Buffer.from(data, "base64"));
};

await metrics(DSF); await page.waitForTimeout(1200);
await shot("frame");

// Every bordered or filled rounded element, in CSS pixels. You will light only a few of these: pick by hand.
const outlines = await page.evaluate(() => {
  const alpha = (c) => { const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return c.includes("/") ? parseFloat(c.split("/")[1]) : 1; const a = m[1].split(/[,\/ ]+/).filter(Boolean); return a.length > 3 ? parseFloat(a[3]) : 1; };
  const res = [], seen = new Set();
  for (const e of document.querySelectorAll("body *")) {
    const r = e.getBoundingClientRect(); if (r.width < 16 || r.height < 14) continue;
    const cs = getComputedStyle(e); if (cs.visibility === "hidden" || cs.display === "none") continue;
    const rad = Math.min(parseFloat(cs.borderTopLeftRadius) || 0, r.height / 2, r.width / 2);
    const bord = parseFloat(cs.borderTopWidth) > 0 && alpha(cs.borderTopColor) > 0.02;
    const fill = alpha(cs.backgroundColor) > 0.02 && rad >= 6;
    if (!bord && !fill) continue;
    const k = [r.x, r.y, r.width, r.height].map(Math.round).join(); if (seen.has(k)) continue; seen.add(k);
    res.push({ x: +r.x.toFixed(1), y: +r.y.toFixed(1), w: +r.width.toFixed(1), h: +r.height.toFixed(1), r: +rad.toFixed(1), label: (e.getAttribute("aria-label") || e.textContent || "").trim().slice(0, 30) });
  }
  return res;
});
fs.writeFileSync(`${OUT}/outlines.json`, JSON.stringify(outlines, null, 1));
console.log(outlines.length, "outlines ->", `${OUT}/outlines.json`);

if (TEXT) {
  // One frame per typed letter, cropped to the input's surroundings, so the film types with the app's real text rendering.
  const box = await page.evaluate((sel) => { const r = document.querySelector(sel).getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }, INPUT);
  const clip = { x: Math.round(box[0] - 80), y: Math.round(box[1] - 26), width: Math.min(W, Math.round(box[2] + 300)), height: Math.round(box[3] + 52) };
  await page.locator(INPUT).first().click();
  for (let i = 0; i <= TEXT.length; i++) {
    if (i) await page.keyboard.type(TEXT[i - 1]);
    await page.waitForTimeout(110);
    await shot(`type/t${String(i).padStart(2, "0")}`, clip);
  }
  // The send control, very dense, for the macro shot. --send is a CSS selector for it.
  const send = arg("send", "");
  const sb = send ? await page.evaluate((sel) => { const r = document.querySelector(sel)?.getBoundingClientRect(); return r ? [r.x, r.y, r.width, r.height] : null; }, send) : null;
  if (sb) {
    await metrics(MACRO); await page.waitForTimeout(1000);
    const mc = { x: Math.round(sb[0] + sb[2] / 2 - 158), y: Math.round(sb[1] + sb[3] / 2 - 80), width: 300, height: 160 };
    await shot("macro", mc);
    await page.mouse.move(sb[0] + sb[2] / 2, sb[1] + sb[3] / 2); await page.waitForTimeout(400);
    await shot("macro-hover", mc);
    console.log("macro clip", JSON.stringify(mc));
  }
  console.log("type clip", JSON.stringify(clip), "input", JSON.stringify(box), "send", JSON.stringify(sb));
  await page.locator(INPUT).first().fill("").catch(() => {});   // leave the app as it was
}
await cdp.send("Emulation.clearDeviceMetricsOverride");
await browser.close();
