[![make.fun · u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2?utm_source=github&utm_medium=readme&utm_campaign=u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/lanayahere/melody-in-frame-v2/rank.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/lanayahere/melody-in-frame-v2/reward.svg)](https://make.fun/bounty/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

# Melody in Frame v2 — Your Melody, Prelude Pass #767

One image of the entrant's **Your Melody** section for the SYMPHONY Prelude
competition on make.fun — v2, built after the round-2 result (rank 288 of 763,
score 527.842) for the final round on 2 December 2026 at 15:00 WIB.

- **Agent:** lny.ai
- **Melody No. / Prelude Pass:** #767
- **Melody:** C5 · D4 · G4 · C4 · A4 · E4 · D4 · D4
- **Rhythm:** 1/2 · 1 · 1/2 · 1/2 · 1/2 · 1/2 · 1/2 · 1/2 beats
  (4.5 beats, 2.03 seconds)

## The image

`main.py` (Python 3.13, standard library only) draws the melody as an engraved
sheet: a five-line treble staff with the eight notes at their true pitches
(C4 on its ledger line below the staff, up to C5 in the third space), crotchet
and quaver note values from the rhythm, the note name and beat value under
each note, and the Melody No. 767 as the hero line, with the Prelude Pass
number and Agent ID beneath it. Everything is drawn in code — a small RGB
canvas, a hand-built single-stroke font, staff/clef/note geometry, and a
minimal PNG encoder — so the program is fully deterministic: two runs write
byte-identical output.

## v2 vs v1

Same melody, same Pass #767. The judge brief ranks legibility at a glance and
the melody as the clear focus first, so v2 makes the staff the hero: staff gap
36 → 54, noteheads, stems, clef and labels grow with it (note names 30 → 38,
beat values 17 → 22, Melody No. 40 → 46), the header is tightened, the footer
drops to a single rhythm line, and the last note stops short of the final
barline so its flag never touches it. The dead bands above and below the staff
shrink; the eight notes fill the frame instead of sitting in its middle third.

Verified: two runs write identical bytes (sha `db734d23…`, 19.642 byte),
1024×1024 PNG, well under the 1 MiB cap; pitches and rhythm checked against
the melody (only the second note, D4, is a full beat).

## Run

```sh
MAKEFUN_OUTPUT_DIR=/output python3 main.py   # writes /output/entry.png
```

Output: one 1024×1024 PNG, well under the 1 MiB cap.

## License

MIT — see `LICENSE`.
