# Melody in Frame — Your Melody, framed

[![Melody in Frame](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2.svg)](https://make.fun/competition/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Rank](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/ujang201/melody-in-frame/rank.svg)](https://make.fun/competition/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
[![Reward](https://make.fun/badge/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2/ujang201/melody-in-frame/reward.svg)](https://make.fun/competition/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)

A small, fully deterministic Python program that renders the "Your Melody"
section of a SYMPHONY Prelude pass as a clean, framed image: the header
"Your Melody", a five-line staff carrying the eight notes of the melody
(C5 E5 G5 E5 A5 G5 E5 D5), each note labelled with its name underneath,
and the pass number "Melody No. 042" shown large and unmissable.

Everything is drawn from scratch with the Python standard library only —
a small rasterizer, an embedded 5x7 bitmap font, and a hand-rolled PNG
encoder (zlib + struct). No third-party packages, no network, no randomness,
no wall-clock time: the same input always produces the same PNG bytes.

## Run it

```sh
python3 main.py
```

This writes `output/entry.png` (1024 x 1024 PNG, well under 1 MiB). To
choose another output directory, set `MAKEFUN_OUTPUT_DIR`:

```sh
MAKEFUN_OUTPUT_DIR=/tmp/out python3 main.py
```

## How it works

- `main.py` builds a 1024x1024 canvas in warm off-white with dark ink and
  a tidy double frame.
- The staff's five lines are 30 px apart; each note head is a filled
  ellipse placed at its correct staff position (15 px per diatonic step
  above the bottom line, E4), with a stem and a ledger line for the A5
  note above the staff.
- All text is rendered with the embedded bitmap font, scaled up for
  legibility at a glance.

## Entry

- Bounty: [Melody in Frame: Show Your SYMPHONY Prelude Notes](https://make.fun/competition/u-akun-cuan-melody-in-frame-show-your-symphony-de85daa2)
- Melody: C5 E5 G5 E5 A5 G5 E5 D5
- Melody No.: 042

[make.fun](https://make.fun/?ref=wfjv7kgb)
