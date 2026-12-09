# The light system

All numbers are for a 1920x1080 frame and an app captured as a 1440x900 window. `s` is the camera scale of the shot.

## Layer stack

One `.world` element is the app at its own CSS size (1440x900), `transform-origin: 0 0`, scaled and moved by the camera. It carries three custom properties: `--lx`, `--ly` (where the light is, in app pixels) and `--r` (its radius). Inside it, bottom to top:

| Layer | What | How it is lit |
|---|---|---|
| `.amb` | the capture | flat opacity 0.04: the app is barely there everywhere |
| `.lit` | the same capture, plus any swapped-in crops (typing frames, macro crop) | radial mask at the light: opaque to 0.5 r, 0.32 at 1.05 r, gone by 1.9 r |
| `.sheen` | a white radial wash at the light | 5.5% white fading out by 1.5 r: the surface catches a little light |
| `.edges` | SVG outlines of the few chosen elements | radial mask, tighter than the content: 0.75 at 0.4 r, 0.2 at 0.8 r, gone by 1.25 r |

The background outside the world is `#000`. The masks are plain CSS:

```css
.lit   { mask-image: radial-gradient(circle at var(--lx) var(--ly), #000 0, rgb(0 0 0 / .9) calc(var(--r)*.5), rgb(0 0 0 / .32) calc(var(--r)*1.05), transparent calc(var(--r)*1.9)); }
.edges { mask-image: radial-gradient(circle at var(--lx) var(--ly), #000 0, rgb(0 0 0 / .75) calc(var(--r)*.4), rgb(0 0 0 / .2) calc(var(--r)*.8), transparent calc(var(--r)*1.25)); }
```

GSAP tweens the properties as strings with units: `tl.to(world, { "--lx": "300px", "--r": "215px" })`. Everything stays a function of timeline time, so renders are deterministic.

## Edge lines

- Stroke white, 1.5 px, `vector-effect: non-scaling-stroke` so the weight holds at any camera scale.
- Halo: `drop-shadow(0 0 0.5px rgb(255 255 255 / .7)) drop-shadow(0 0 5px rgb(255 255 255 / .22))`. The filter is applied before the mask, so the halo fades with the line.
- Filter radii are in app pixels and grow with the camera. At scales above about 6, drop the edge layer to 0.6 opacity.

## Light sizes that work

| Shot | Scale | `--r` |
|---|---|---|
| Window corner | 3.3 | 150 growing to 215 |
| A column of rows, very close | 4.6 | 125 |
| A text field while typing | 3.4 | 150, `--lx` riding the caret |
| Macro on one button | 9 | 70 |

The light leads the camera slightly and both use the same ease (`sine.inOut`), so things come up just before they reach the middle of the frame.

## The scan line

For a result appearing. The world's masks are swapped for linear ones driven by `--sx`:

- content: `linear-gradient(90deg, #000 calc(var(--sx) - 46px), transparent var(--sx))`, a wipe;
- edges: a band, bright at `--sx` and fading 330 px behind it.

A white vertical bar in screen space travels in step: `screenX = 960 + (sx - cx) * scale`. Before it passes, the result exists as hairline boxes at 0.2 opacity (the card, and plain rectangles where its parts will be). In a teaser the line stops short of the end and the shot cuts.

The bar is born from the click before it: the pressed button turns into a white disc, folds to a small pill (`scaleX .07, scaleY .3`), then stretches into a spindle (`scaleX .018, scaleY 2.4`, `border-radius: 50%` keeps the ends tapered).

## Streaks

A cut is a main streak plus ten thin lines at fixed pseudo-random heights, each with its own speed and opacity (0.12 to 0.56), all travelling left to right. The main streak is 760x5 px with a gradient that is brightest at 82% of its length and a soft shadow. Under text, a slower streak (`sine.inOut`, 1.2 to 1.6 s) crosses as the letters arrive.

## Text

46 px, weight 480, centred, white. Letters are separate inline-block spans: opacity 0 and `blur(10px)` to sharp over 0.5 s, 30 to 34 ms apart. Lines leave the same way, faster.

## Corrections that shaped this

Each of these was a rejected version.

1. **A lit screenshot with dashes on top** read as level one. The fix was the light: masks on every layer, driven by one moving point.
2. **Every element outlined.** It looked like borders had been added everywhere. Edges went down to the window and its large panels.
3. **Panel and card edges still lit.** Inner lines are not the subject. Final rule: the outer window edge and a few buttons, nothing inside.
4. **Glow too strong.** The halo dropped to 22% white at 5 px and the bright running dashes were removed entirely.
5. **A full walkthrough** when a sneak peek was wanted. The pulled-back window, the full answer and the feature list were cut; every shot became a close-up.
6. **Captures from the web copy of a desktop app** were missing the tab bar and the framed chat. Capture the surface that ships.
