---
name: light-trace-teaser
description: Make a dark "light-trace" teaser for a product's UI - a pure black frame where a travelling point of light reveals close-up glimpses of the real interface, cut on the beat with light streaks, ending on a line and the mark. Built in HyperFrames from high-density captures of the real app. Use whenever someone wants a teaser, sneak peek or "coming soon" video for a new UI, redesign or dark theme, asks for a video "like this" with glowing lines tracing an interface on black, or wants a premium dark product video without showing the whole product.
---

# Light-trace teaser

A 20 to 25 second film on pure black. Nothing is shown outright: one light travels, and the interface exists only near it. Each shot is a close-up glimpse; the window is never seen whole.

It needs HyperFrames (start at the `hyperframes` skill for the render contract and CLI) and a running copy of the product.

## The one idea

**A light, not a highlight.** The first attempts at this look fail the same way: a lit screenshot with glowing outlines drawn on top. That reads as a wireframe overlay. In the real look every layer is masked by the same moving light:

- the UI itself is visible near the light and falls into black with distance;
- a thin edge line is visible only near the light, with a faint halo;
- nothing else glows.

Read `references/light-system.md` before writing any scene. It has the layer stack, the mask numbers and the mistakes that were corrected on the way.

## What is here

| Path | Holds |
|---|---|
| `references/light-system.md` | The layer stack, mask maths, glow numbers, streaks, scan line, and the corrections that shaped them |
| `references/shots.md` | The shot list, what each glimpse is for, timing on the beat, sound |
| `scripts/capture_app.mjs` | Captures a running app at 4x to 10x density through its debugging port, types a request letter by letter, lists every element's outline |
| `scripts/ref_sheets.sh` | Dense contact sheets of a reference film |
| `templates/build.py` | The generator: one Python file that writes `index.html` and every scene. A worked example; every coordinate must be replaced |

## Steps

### 1. Decide what the glimpses are

Ask what is new, then pick four to six things that can each be recognised in a close-up: a corner of the window, a row of items with colour in it, a control being used, a result appearing. Write them down as a list of crops, not as a storyline. If the person gave a reference film, run `scripts/ref_sheets.sh` on it and look at how things appear, frame by frame, before planning anything. Measure it: background colour, line weight, how far the glow reaches, text size.

A teaser never shows the product whole. No pulled-back shot, not even at the end.

### 2. Capture the real product

Captures must come from the surface people will actually use. A web copy of a desktop app can lack the window frame, tab bar and other chrome; if the product is a desktop app, capture the desktop app.

- Start it with a debugging port, on throwaway demo data and a throwaway profile, never on the person's real data or signed-in profile. Electron: `--remote-debugging-port=9333 --user-data-dir=<empty dir>`.
- Put it in the theme the film needs through the app's own setting.
- `node scripts/capture_app.mjs --port 9333 --out cap` for a full frame and `outlines.json`.
- For the typing shot: `--type "<the request>" --input "<selector>" --send "<selector>"`. It saves one frame per letter and a 10x crop of the send control.
- An app whose chrome is split across pages (a tab bar in its own view) shows up as several targets. Capture each and place them by their offset in the window.
- Close the test copy when done.

Use demo content that reads well in close-up: real-looking names, no "New folder 2". Rename placeholders in the demo data before capturing.

### 3. Choose the few lit edges

Open `outlines.json`. You will use almost none of it. Lit edges go on:

- the outer window edge;
- at most one or two controls per shot, the ones the shot is about (the active tab, the field being typed in, the button being pressed).

Cards, rows, dividers, pills and message bubbles get no line. They are content and the light on the capture is enough. This was the most repeated correction; see the reference.

### 4. Build

Copy `templates/build.py` to `tools/build.py` in a new HyperFrames project (`npx hyperframes init <dir>`), put the captures in `assets/ui/` and `assets/type/`, and replace every coordinate. The file explains its own parts:

- `world()`: the app at its own CSS size with the ambient copy, the lit copy, the sheen and the edge lines.
- `light()`: moves `--lx`, `--ly`, `--r`. `cam()`: places a point of the app at a point of the frame at a scale.
- `sweep()`: the streak and its field of thin lines. `out()`: ends a glimpse.
- `letters()`: text arriving letter by letter out of a blur.

Run `python3 tools/build.py`, then `npx hyperframes check --json`, then look at frames with `npx hyperframes snapshot --at <times>`.

### 5. Check before showing it

Look at real frames, at full size, for each of these:

1. Is any shot showing the whole window, or enough of it to read as the whole? Tighten it.
2. Count the lit edges in each frame. More than two or three is too many.
3. Is the glow the first thing you notice? Then it is too strong.
4. Is UI text at least 28 px on a 1080 frame in every glimpse?
5. Does frame 0 show something, or is it black? For a social post, open on the lit glimpse.
6. Stills are not the film. Say so if you have not watched it play or heard it.

Render when asked: `npx hyperframes render --resolution landscape-4k --fps 60 --quality delivery`. At 4K, 4x captures go slightly soft in shots scaled past 2x; capture those regions denser.

## What not to do

- Outlines on everything, or bright moving dashes along edges.
- A full reveal: a storyline of pick, ask and answer with the whole window at the end is a launch film, not a teaser.
- Redrawing the UI when a capture exists. Draw only what the app cannot give you (the OS window buttons), and say that you did.
- Calm ambient music. A teaser wants a loud bed with a hit on each cut.
- Copying a reference film's product, words or art. Take the lighting and the pacing; every pixel of content is the product's own.
