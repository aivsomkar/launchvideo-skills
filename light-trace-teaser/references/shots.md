# Shots, timing and sound

## The shot list

Seven scenes, 48 beats at 122 BPM, 23.6 s. Lengths are in beats; change the content, keep the proportions.

| # | Scene | Beats | The glimpse | Light |
|---|---|---|---|---|
| 1 | corner | 4 | The window's top-left corner: its controls and whatever is new there (tabs, a switcher) | Starts at the corner, slides along the top |
| 2 | rows (`bots` in the template) | 5 | Very close on a column of items with colour in them, passing | Rides down with the camera; one or two rows lit at a time |
| 3 | frame | 5 | A structural detail of the redesign: a card corner, a new toolbar | Along one edge, round the corner, down the side |
| 4 | ask | 10 | A request typed at real speed, seen only around the caret; then a punch-in on Send and a click | On the caret; then on the button |
| 5 | result | 8 | The scan line uncovers part of the answer and stops short | Linear, at the scan line |
| 6 | words | 8 | Two short lines, one after the other | Streaks |
| 7 | end | 8 | The mark and the address, soft glow behind | None |

Scene 1 is also frame 0: it should already show the lit corner, not black.

## Rules for a glimpse

- One subject per shot, filling at least 40% of the frame.
- UI text at least 28 px on a 1080 frame after scaling. If a moment is too small to read, push in; do not speed up.
- The camera drifts the whole time (`sine.inOut` over the shot). Nothing sits perfectly still, and nothing whips.
- Typing is 70 ms a letter. Do not speed it up to save time; shorten the request.
- The cursor is a plain arrow about 5% of the frame, enters from off-screen, and its click causes the next thing on the same frame.

## Words

Two lines of two to four words, then the mark. For a teaser: the name of what is coming, then when. Do not write a date or "soon" unless the person confirms it.

## Music and sound

- A loud bed with a clear beat, entered at its drop, not its intro. Get the beat grid with `npx hyperframes beats <file> --json` and put every cut on a beat.
- A swoosh into each cut and a low hit on it, except where a riser leads into the result.
- A soft key tick on every third letter while typing; a click on each real cursor click.
- Each effect starts at (its picture's time - the file's measured peak + one frame). Mix lands around -14 to -12 LUFS with peaks under -1 dB. Measure the render; say if you have not heard it.
