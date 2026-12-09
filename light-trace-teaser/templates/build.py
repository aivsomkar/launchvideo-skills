#!/usr/bin/env python3
"""Light-trace teaser generator. Writes index.html and compositions/*.html for a HyperFrames project.
Run from the project root: python3 tools/build.py

A teaser: close-up glimpses of the real UI, each one found by a travelling light. The window is never shown whole.

EDIT BEFORE RUNNING (everything marked EDIT):
  - BEAT / B0: your music's beat length and the time of its first beat (npx hyperframes beats <file> --json)
  - EDGE, CARD, WIN and every cam()/light() coordinate: measured from YOUR captures (scripts/capture_app.mjs prints them).
    All coordinates are the app's own CSS pixels in a 1440x900 window.
  - the request text frames in assets/type/, the two word lines, the end lockup
The numbers below are a worked example from one real film; they will not fit another app."""
import subprocess, array, os, json, re, random
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BEAT = 0.4918; B0 = 0.02            # the bed enters at its drop (file 15.77 s); beat k lands at B0 + k * BEAT
beat = lambda k: round(B0 + BEAT * k, 3)
NAMES = ["corner", "bots", "frame", "ask", "result", "words", "end"]
S = [0, beat(4), beat(9), beat(14), beat(24), beat(32), beat(40)]
END = beat(48)
D = [round((S[i + 1] if i < 6 else END) - S[i], 3) for i in range(7)]
AT = dict(zip(NAMES, S)); DUR = dict(zip(NAMES, D))

def peak(f):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", f"{ROOT}/assets/sfx/{f}.mp3", "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True).stdout
    a = array.array("h", raw); m = max(range(len(a)), key=lambda i: abs(a[i]))
    return m / 8000, len(a) / 8000
PEAK = {f: peak(f) for f in ["click", "key", "swoosh", "whoosh", "pop", "riser", "boom"]}

rr = lambda x, y, w, h, r: f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}"/>'
WIN = rr(0.5, 0.5, 1439, 899, 12)
# only the outer window edge and a few controls carry a lit edge; everything else is plain content
CARD = rr(280.5, 40.5, 1149, 849, 16)      # the chat, a card with the frame on all four sides
EDGE = {
    "corner": WIN + rr(79, 6, 110, 28, 14),
    "bots": WIN,
    "frame": WIN + CARD,
    "ask": rr(495, 477, 720, 44, 22) + '<circle cx="1193" cy="499" r="14"/>',
    "result": rr(495, 174, 600, 338, 16),
}
# the desktop window's own top-left: the traffic lights and the workspace tabs (the tab bar is its own page in the app)
CHROME = '<img class="rail" src="assets/ui/rail.png" alt="" />' + "".join(f'<div class="tl" style="left:{x}px; background:{c}"></div>' for x, c in [(14, "#ff5f57"), (34, "#febc2e"), (54, "#28c840")])
def chars(i, text):
    return "".join(f'<span id="{i}-{k}" class="ch">{"&nbsp;" if c == " " else c}</span>' for k, c in enumerate(text))
CURSOR = '<svg viewBox="-2 -2 18 26"><path d="M0 0 L0 17.2 L4.5 13 L7.5 20 L10.2 18.8 L7.3 12 L13.2 12 Z" fill="#0b0b0b" stroke="#fff" stroke-width="1.3" stroke-linejoin="round"/></svg>'
random.seed(7)
def field(p):
    """The main streak and the thin lines that fly with it."""
    o = []
    for k in range(10):
        y = random.choice([-1, 1]) * random.randint(40, 430) + 540; w = random.randint(90, 420)
        o.append(f'<div id="{p}-f{k}" class="sf" data-layout-allow-overflow style="top:{y}px; width:{w}px; opacity:0"></div>')
    return f'<div id="{p}-s" class="streak" data-layout-allow-overflow style="opacity:0"></div>' + "".join(o)

HELP = """
      const cam = (cx, cy, s, sx = 960, sy = 540) => ({ x: sx - cx * s, y: sy - cy * s, scale: s });
      const px = (o) => Object.fromEntries(Object.entries(o).map(([k, v]) => [k, k.startsWith("--") ? v + "px" : v]));
      // the light: --lx/--ly/--r on a world; edges and content exist only near it
      const light = (tl, w, to, at) => tl.to(w, px(to), at);
      // the streak and its field cross the frame
      const sweep = (tl, p, at, dur, from = -700, to = 2300, ease = "power2.in") => {
        tl.fromTo(p + "-s", { x: from, opacity: 1 }, { x: to, opacity: 1, duration: dur, ease, immediateRender: false }, at);
        tl.set(p + "-s", { opacity: 0 }, at + dur);
        for (let k = 0; k < 10; k++) {
          const lag = ((k * 37) % 10) / 22, d = dur * (0.75 + ((k * 13) % 7) / 10), o = 0.12 + ((k * 7) % 5) / 9;
          tl.fromTo(p + "-f" + k, { x: from - 300 - k * 60, opacity: o }, { x: to + 200, opacity: o, duration: d, ease: "power1.in", immediateRender: false }, at + lag * 0.4);
          tl.set(p + "-f" + k, { opacity: 0 }, at + lag * 0.4 + d);
        }
      };
      // a glimpse ends: the light dies and streaks cross
      const out = (tl, p, w, D) => { light(tl, w, { "--r": 0, duration: 0.3, ease: "power2.in" }, D - 0.34); tl.to(w + "-amb", { opacity: 0, duration: 0.2 }, D - 0.24); sweep(tl, p, D - 0.42, 0.42); };
      // letters come out of the dark one after another
      const letters = (tl, sel, at, each = 0.03) => tl.fromTo(sel, { opacity: 0, filter: "blur(10px)" }, { opacity: 1, filter: "blur(0px)", duration: 0.5, ease: "power2.out", stagger: each }, at);
"""

def scene(name, css, html, js, rep={}):
    for k, v in rep.items():
        js = js.replace(f"@{k}@", str(v)); html = html.replace(f"@{k}@", str(v)); css = css.replace(f"@{k}@", str(v))
    open(f"{ROOT}/compositions/{name}.html", "w").write(f"""<template>
  <style>
    #root {{ position: absolute; inset: 0; background: #000; overflow: hidden; }}
{css}
  </style>
  <div id="root" data-composition-id="{name}" data-width="1920" data-height="1080">
{html}
  </div>
  <script>
    (function () {{
      const tl = gsap.timeline({{ paused: true }});
{HELP}
{js}
      window.__timelines["{name}"] = tl;
    }})();
  </script>
</template>
""")

def world(i, shot, edge_svg, more="", style="", mid=""):
    return f"""<div id="{i}" class="world" data-layout-allow-overflow style="{style}">
        <img id="{i}-amb" class="amb" src="assets/ui/{shot}" alt="" />
        <div id="{i}-lit" class="lit" data-layout-allow-overflow><img class="shot" src="assets/ui/{shot}" alt="" />{more}</div>
        <div class="sheen"></div>
        <svg id="{i}-edges" class="edges" viewBox="0 0 1440 900">{edge_svg}</svg>
        {mid}
      </div>"""

# ------------------------------------------------------------------ 1. corner: a line of light finds the window's corner and its workspaces
scene("corner", "", f"""
    {world("co-w", "home.png", EDGE["corner"], CHROME, "--lx:20px; --ly:40px; --r:150px")}
    {field("co")}
""", """
      const D = @D@, W = "#co-w";
      gsap.set(W, { x: 560, y: 330, scale: 3.3 });
      light(tl, W, { "--lx": 130, "--ly": 22, "--r": 190, duration: 0.7, ease: "power2.inOut" }, 0);
      light(tl, W, { "--lx": 300, "--ly": 24, "--r": 215, duration: D - 0.9, ease: "sine.inOut" }, 0.6);
      tl.to(W, { x: 330, y: 360, duration: D, ease: "sine.inOut" }, 0);
      out(tl, "#co", W, D);
""", {"D": DUR["corner"]})

# ------------------------------------------------------------------ 2. bots: faces pass in the dark
scene("bots", "", f"""
    {world("bo-w", "home.png", EDGE["bots"], CHROME, "--lx:70px; --ly:262px; --r:0px")}
    {field("bo")}
""", """
      const D = @D@, W = "#bo-w";
      gsap.set(W, cam(118, 292, 4.6, 900, 540));
      light(tl, W, { "--r": 125, duration: 0.35, ease: "power2.out" }, 0.02);
      tl.to(W, { ...cam(118, 536, 4.6, 900, 540), duration: D - 0.1, ease: "sine.inOut" }, 0.05);
      light(tl, W, { "--ly": 548, duration: D - 0.25, ease: "sine.inOut" }, 0.05);
      out(tl, "#bo", W, D);
""", {"D": DUR["bots"]})

# ------------------------------------------------------------------ 2b. frame: the chat is a card now; its corner, and the window's own controls
scene("frame", "", f"""
    {world("fr-w", "result.png", EDGE["frame"], CHROME, "--lx:1080px; --ly:44px; --r:0px")}
    {field("fr")}
""", """
      const D = @D@, W = "#fr-w";
      gsap.set(W, cam(1210, 70, 3.3, 900, 500));
      light(tl, W, { "--r": 200, duration: 0.35, ease: "power2.out" }, 0.02);
      // along the card's top edge, round its corner, down its side
      light(tl, W, { "--lx": 1410, "--ly": 46, duration: D * 0.55, ease: "sine.inOut" }, 0.05);
      light(tl, W, { "--lx": 1428, "--ly": 150, "--r": 170, duration: D * 0.4, ease: "sine.inOut" }, D * 0.55);
      tl.to(W, { ...cam(1300, 96, 3.3, 900, 500), duration: D, ease: "sine.inOut" }, 0);
      out(tl, "#fr", W, D);
""", {"D": DUR["frame"]})

# ------------------------------------------------------------------ 3. ask: a request is typed, Send is pressed
N = 34; T0 = 0.3; CH = 0.07
frames = "".join(f'<img id="ask-t{i:02d}" class="ask-t" src="assets/type/t{i:02d}.png" alt="" />' for i in range(N + 1))
PUNCH = round(6 * BEAT, 3); CLICK = round(9 * BEAT, 3)
scene("ask", """
    .ask-t { position: absolute; left: 457px; top: 459px; width: 860px; opacity: 0; }
    #ask-t00 { opacity: 1; }
    #ask-macro, #ask-hover { position: absolute; left: 1035px; top: 419px; width: 300px; opacity: 0; }
    #ask-bloom { position: absolute; left: 1153px; top: 459px; width: 80px; height: 80px; border-radius: 40px; opacity: 0;
      background: radial-gradient(closest-side, rgb(255 255 255 / 0.3), rgb(255 255 255 / 0.07) 55%, transparent); }
    #ask-cursor { position: absolute; left: 0; top: 0; width: 86px; height: 124px; opacity: 0; transform-origin: 0 0; }
    #ask-dot { position: absolute; left: 834px; top: 414px; width: 252px; height: 252px; border-radius: 50%; background: #fff; opacity: 0; box-shadow: 0 0 70px 14px rgb(255 255 255 / 0.6); }
""", f"""
    <div id="ask-all" data-layout-allow-overflow>
      {world("ask-w", "home.png", EDGE["ask"],
             frames + '<img id="ask-macro" src="assets/ui/macro.png" alt="" /><img id="ask-hover" src="assets/ui/macro-hover.png" alt="" /><div id="ask-bloom"></div>', "--lx:545px; --ly:493px; --r:0px")}
    </div>
    <div id="ask-cursor">{CURSOR}</div>
    <div id="ask-dot"></div>
    {field("ask")}
""", """
      const D = @D@, PUNCH = @PUNCH@, CLICK = @CLICK@, W = "#ask-w";
      // close on the composer: only the words being typed are in the light
      gsap.set(W, cam(640, 499, 3.4, 960, 540));
      light(tl, W, { "--r": 150, duration: 0.4, ease: "power2.out" }, 0.02);
      for (let i = 1; i <= @N@; i++) tl.set("#ask-t" + String(i).padStart(2, "0"), { opacity: 1 }, @T0@ + i * @CH@);
      light(tl, W, { "--lx": 780, duration: @N@ * @CH@, ease: "none" }, @T0@);
      tl.to(W, { ...cam(750, 499, 3.4, 960, 540), duration: @N@ * @CH@ + 0.2, ease: "sine.inOut" }, @T0@);
      // punch in on Send
      tl.to(W, { ...cam(1193, 499, 9, 960, 540), duration: 0.6, ease: "expo.inOut" }, PUNCH);
      light(tl, W, { "--lx": 1193, "--ly": 499, "--r": 70, duration: 0.6, ease: "expo.inOut" }, PUNCH);
      tl.set("#ask-macro", { opacity: 1 }, PUNCH + 0.3);
      tl.to("#ask-w-edges", { opacity: 0.6, duration: 0.5 }, PUNCH + 0.1);
      tl.set(["#ask-w-amb", ".ask-t"], { opacity: 0 }, PUNCH + 0.62);
      tl.fromTo("#ask-cursor", { x: 1560, y: 1120, opacity: 1 }, { x: 978, y: 566, opacity: 1, duration: 0.55, ease: "power3.out", immediateRender: false }, PUNCH + 0.45);
      tl.set("#ask-hover", { opacity: 1 }, PUNCH + 0.9);
      tl.to("#ask-bloom", { opacity: 1, duration: 0.3, ease: "power2.out" }, PUNCH + 0.85);
      tl.to("#ask-cursor", { scale: 0.84, duration: 0.08, ease: "power2.in" }, CLICK - 0.08);
      tl.to("#ask-cursor", { scale: 1, opacity: 0, duration: 0.2, ease: "power2.out" }, CLICK + 0.02);
      // the click: the button turns to light, folds to a pill, then stretches into a spindle
      tl.fromTo("#ask-dot", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.07, ease: "power2.out", immediateRender: false }, CLICK);
      light(tl, W, { "--r": 0, duration: 0.2, ease: "power2.in" }, CLICK + 0.03);
      tl.to("#ask-dot", { scaleX: 0.07, scaleY: 0.3, duration: 0.16, ease: "power3.in" }, CLICK + 0.07);
      tl.to("#ask-dot", { scaleX: 0.018, scaleY: 2.4, duration: D - CLICK - 0.24, ease: "expo.out" }, CLICK + 0.23);
""", {"D": DUR["ask"], "PUNCH": PUNCH, "CLICK": CLICK, "N": N, "T0": T0, "CH": CH})

# ------------------------------------------------------------------ 4. result: a scan line shows a part of the answer, no more
wire = rr(495, 174, 600, 338, 16) + "".join(rr(*b) for b in [(535, 255, 142, 149, 2), (724, 313, 142, 91, 2), (913, 375, 142, 29, 2), (511, 193, 220, 14, 4), (511, 216, 214, 10, 4)])
SC = 2.7; CX, CY = 765, 335
SCAN0, SCAN1 = 495, 900
sxs = lambda v: round(960 + (v - CX) * SC, 1)
LW = "linear-gradient(90deg, #000 calc(var(--sx) - 46px), transparent var(--sx))"
LE = "linear-gradient(90deg, transparent calc(var(--sx) - 330px), rgb(0 0 0 / 0.5) calc(var(--sx) - 90px), #000 var(--sx), transparent calc(var(--sx) + 18px))"
scene("result", f"""
    #res-w .lit {{ -webkit-mask-image: {LW}; mask-image: {LW}; }}
    #res-w .edges {{ -webkit-mask-image: {LE}; mask-image: {LE}; }}
    #res-w .amb, #res-w .sheen {{ display: none; }}
    #res-wire {{ position: absolute; left: 0; top: 0; width: 1440px; height: 900px; overflow: visible; }}
    #res-wire rect {{ fill: none; stroke: #f5f5f5; stroke-width: 1px; vector-effect: non-scaling-stroke; opacity: 0; }}
    #res-sp {{ position: absolute; left: 834px; top: 414px; width: 252px; height: 252px; border-radius: 50%; background: #fff; box-shadow: 0 0 70px 14px rgb(255 255 255 / 0.6); }}
""", f"""
    <div id="res-all" data-layout-allow-overflow>
      {world("res-w", "result.png", EDGE["result"], "", f"--sx:{SCAN0}px; --lx:0px; --ly:0px; --r:0px", f'<svg id="res-wire" viewBox="0 0 1440 900">{wire}</svg>')}
    </div>
    <div id="res-sp" data-layout-allow-overflow></div>
    {field("res")}
""", """
      const D = @D@, W = "#res-w";
      gsap.set(W, cam(@CX@, @CY@, @SC@));
      gsap.set("#res-sp", { scaleX: 0.018, scaleY: 2.4 });
      // the spindle becomes a scan line
      tl.to("#res-sp", { x: @X0@ - 960, scaleY: 4.6, scaleX: 0.014, duration: 0.45, ease: "expo.inOut" }, 0.02);
      // the answer first exists as empty outlines
      tl.to("#res-wire rect", { opacity: 0.2, duration: 0.3, ease: "power1.out", stagger: 0.05 }, 0.15);
      // the line crosses; behind it the real answer is there. It stops short: this is a glimpse.
      tl.to("#res-sp", { x: @X1@ - 960, duration: D - 1.0, ease: "sine.inOut" }, 0.5);
      tl.to(W, { "--sx": "@S1@px", duration: D - 1.0, ease: "sine.inOut" }, 0.5);
      tl.to(W, { ...cam(@CX@ + 40, @CY@ + 10, @SC@ * 1.06), duration: D, ease: "none" }, 0);
      tl.to(["#res-all", "#res-sp"], { opacity: 0, duration: 0.22, ease: "power2.in" }, D - 0.26);
      sweep(tl, "#res", D - 0.42, 0.42);
""", {"D": DUR["result"], "X0": sxs(SCAN0), "X1": sxs(SCAN1), "S1": SCAN1, "SC": SC, "CX": CX, "CY": CY})

# ------------------------------------------------------------------ 5. words
L1, L2 = "The new Product.", "Coming soon."
scene("words", """
    .wd { position: absolute; left: 0; top: 500px; width: 1920px; text-align: center; white-space: nowrap; }
""", f"""
    <div id="wd-a" class="wd line" data-var-text="line-1">{chars("wa", L1)}</div>
    <div id="wd-b" class="wd line" data-var-text="line-2" data-layout-allow-overlap>{chars("wb", L2)}</div>
    {field("wd")}
""", """
      const D = @D@, HALF = @HALF@;
      gsap.set("#wd-b .ch", { opacity: 0 });
      sweep(tl, "#wd", 0.0, 1.2, -700, 2300, "sine.inOut");
      letters(tl, "#wd-a .ch", 0.25, 0.034);
      tl.to("#wd-a .ch", { opacity: 0, filter: "blur(10px)", duration: 0.22, ease: "power2.in", stagger: 0.01 }, HALF - 0.3);
      sweep(tl, "#wd", HALF - 0.35, 1.0, -700, 2300, "sine.inOut");
      letters(tl, "#wd-b .ch", HALF + 0.02, 0.034);
      tl.to("#wd-b .ch", { opacity: 0, filter: "blur(10px)", duration: 0.22, ease: "power2.in", stagger: 0.01 }, D - 0.4);
      sweep(tl, "#wd", D - 0.5, 0.5);
""", {"D": DUR["words"], "HALF": round(4 * BEAT, 3)})

# ------------------------------------------------------------------ 6. end
mascot = open(f"{ROOT}/assets/brand/mark.svg").read()
mascot = re.sub(r'<svg[^>]*>', '<svg id="end-mark" viewBox="0 0 100 100">', mascot, count=1).replace("<title>mark</title>", "")
scene("end", """
    #end-glow { position: absolute; left: 460px; top: 300px; width: 1000px; height: 480px; background: radial-gradient(closest-side, rgb(255 255 255 / 0.12), rgb(255 255 255 / 0.035) 55%, transparent); opacity: 0; }
    #end-lock { position: absolute; left: 0; top: 478px; width: 1920px; height: 124px; display: flex; align-items: center; justify-content: center; gap: 26px; }
    #end-mark { width: 100px; height: 118px; opacity: 0; overflow: visible; }
    #end-word { font-size: 76px; line-height: 96px; font-weight: 560; letter-spacing: -0.02em; color: #f5f5f5; white-space: nowrap; }
""", f"""
    <div id="end-glow"></div>
    <div id="end-lock">
      {mascot}
      <div id="end-word" data-var-text="site">{chars("end", "example.com")}</div>
    </div>
    {field("end")}
""", """
      const D = @D@;
      sweep(tl, "#end", 0.0, 1.0, -700, 2300, "sine.inOut");
      tl.fromTo("#end-mark", { opacity: 0, scale: 0.4, rotation: -18 }, { opacity: 1, scale: 1, rotation: 0, duration: 0.55, ease: "back.out(1.9)" }, 0.12);
      letters(tl, "#end-word .ch", 0.38, 0.03);
      tl.fromTo("#end-glow", { opacity: 0 }, { opacity: 1, duration: 1.4, ease: "power1.out" }, 0.3);
      // the mark blinks, twice (needs #eye-left and #eye-right in the SVG; delete if yours has none)
      [1.6, 2.7].forEach((at) => {
        tl.to(["#eye-left", "#eye-right"], { scaleY: 0.12, transformOrigin: "50% 50%", duration: 0.07, ease: "power2.in" }, at);
        tl.to(["#eye-left", "#eye-right"], { scaleY: 1, transformOrigin: "50% 50%", duration: 0.12, ease: "power2.out" }, at + 0.09);
      });
""", {"D": DUR["end"]})

# ------------------------------------------------------------------ index
def sfx(i, f, t, vol, track):
    p, d = PEAK[f]
    start = max(0, round(t - p + 1 / 30, 3))
    return f'      <audio id="sx-{i}" class="clip" src="assets/sfx/{f}.mp3" data-start="{start}" data-duration="{round(min(d, 3.0), 2)}" data-track-index="{track}" data-volume="{vol}"></audio>'
A = []
for i in range(1, 7):   # every cut: a streak into it and a hit on it
    A.append(sfx(f"cut{i}", "swoosh", S[i] - 0.2, 0.9, 11 + i % 2))
    if NAMES[i] != "result": A.append(sfx(f"hit{i}", "boom", S[i], 1.0, 13 + i % 2))
for j, i in enumerate(range(1, N + 1, 3)):
    A.append(sfx(f"key{j}", "key", AT["ask"] + T0 + i * CH, 3.2 if j % 2 else 3.9, 15 + j % 2))
A += [sfx("punch", "whoosh", AT["ask"] + PUNCH + 0.3, 0.6, 17), sfx("click-send", "click", AT["ask"] + CLICK, 3.6, 18),
      sfx("riser", "riser", AT["result"] + 0.4, 1.0, 19), sfx("hit-scan", "boom", AT["result"] + 0.45, 1.1, 13), sfx("mark", "pop", AT["end"] + 0.3, 1.1, 18)]
hosts = "\n".join(f'      <div id="{n}" data-composition-id="{n}" data-composition-src="compositions/{n}.html" data-start="{S[i]}" data-duration="{D[i]}" data-track-index="1" data-track-kind="graphics" data-width="1920" data-height="1080"></div>' for i, n in enumerate(NAMES))
RA = "radial-gradient(circle at var(--lx) var(--ly), #000 0, rgb(0 0 0 / 0.9) calc(var(--r) * 0.5), rgb(0 0 0 / 0.32) calc(var(--r) * 1.05), transparent calc(var(--r) * 1.9))"
RE = "radial-gradient(circle at var(--lx) var(--ly), #000 0, rgb(0 0 0 / 0.75) calc(var(--r) * 0.4), rgb(0 0 0 / 0.2) calc(var(--r) * 0.8), transparent calc(var(--r) * 1.25))"
open(f"{ROOT}/index.html", "w").write(f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* The app's own font; every screen is a capture of the real app in its dark theme. */
      @font-face {{ font-family: "Geist"; font-weight: 100 900; src: url("assets/fonts/Geist.woff2") format("woff2"); }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #000; }}
      body {{ font-family: "Geist", system-ui, sans-serif; color: #f5f5f5; -webkit-font-smoothing: antialiased; }}
      /* The app window in its own CSS pixels; the camera scales it. --lx/--ly/--r is the light. */
      .world {{ position: absolute; left: 0; top: 0; width: 1440px; height: 900px; transform-origin: 0 0; border-radius: 12px; overflow: hidden; }}
      .world img.shot, .world img.amb {{ position: absolute; left: 0; top: 0; width: 1440px; height: 900px; display: block; }}
      .world .amb {{ opacity: 0.04; }}
      .world .rail {{ position: absolute; left: 78px; top: 0; width: 440px; }}
      .world .tl {{ position: absolute; top: 14px; width: 12px; height: 12px; border-radius: 6px; }}
      .world .sheen {{ position: absolute; left: 0; top: 0; width: 1440px; height: 900px; background: radial-gradient(circle at var(--lx) var(--ly), rgb(255 255 255 / 0.055), transparent calc(var(--r) * 1.5)); }}
      .world .lit {{ position: absolute; left: 0; top: 0; width: 1440px; height: 900px; -webkit-mask-image: {RA}; mask-image: {RA}; }}
      .world .edges {{ position: absolute; left: 0; top: 0; width: 1440px; height: 900px; overflow: visible; -webkit-mask-image: {RE}; mask-image: {RE};
        filter: drop-shadow(0 0 0.5px rgb(255 255 255 / 0.7)) drop-shadow(0 0 5px rgb(255 255 255 / 0.22)); }}
      .edges rect, .edges path, .edges circle {{ fill: none; stroke: #fff; stroke-width: 1.5px; vector-effect: non-scaling-stroke; }}
      .streak {{ position: absolute; left: 0; top: 537px; width: 760px; height: 5px; border-radius: 3px;
        background: linear-gradient(90deg, transparent, rgb(255 255 255 / 0.35) 45%, #fff 82%, transparent);
        box-shadow: 0 0 22px 5px rgb(255 255 255 / 0.4); filter: blur(1.2px); }}
      .sf {{ position: absolute; left: 0; height: 2px; border-radius: 1px; background: linear-gradient(90deg, transparent, #fff 70%, transparent); filter: blur(0.8px); }}
      .line {{ font-size: 46px; line-height: 80px; font-weight: 480; letter-spacing: -0.01em; color: #f5f5f5; }}
      .ch {{ display: inline-block; }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="main" data-start="0" data-duration="{END}" data-fps="60" data-width="1920" data-height="1080">
      <!-- Cuts sit on beats of the music bed (beat k = {B0} + {BEAT} k s). -->
{hosts}

      <audio id="music" class="clip" src="assets/music/bed.mp3" data-start="0" data-duration="{END}" data-media-start="15.77" data-track-index="10"
        data-automation='{{"version":1,"lanes":[{{"target":"volume","points":[{{"t":0,"v":0.7}},{{"t":{round(END-1.2,2)},"v":0.7}},{{"t":{round(END-0.05,2)},"v":0}}]}}]}}'></audio>
      <!-- Effects: each starts at (its picture's time - the file's measured peak + 1 frame). -->
{chr(10).join(A)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["main"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
""")
for f in os.listdir(f"{ROOT}/compositions"):
    if f[:-5] not in NAMES: os.remove(f"{ROOT}/compositions/{f}")
print("ok", list(zip(NAMES, S, D)), END)
