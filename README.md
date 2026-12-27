# u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b

[![make.fun · u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![rank](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/minhvo7332/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/rank.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)
[![reward](https://make.fun/badge/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/minhvo7332/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b/reward.svg)](https://make.fun/bounty/u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b?utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b)

Gear-Pour Teahouse No. 7: a shopfront that brews time. A deterministic,
pure-stdlib Python program that draws a 600x800 portrait shopfront: a
teahouse whose building IS a giant teapot — glazed teal body, copper lid
for a roof, spout on the left, brass handle on the right, steam curling
up — with "THE STEAMING KETTLE / TEAHOUSE" on a big cream sign and the
number 7 in a brass-ringed plaque on the arched door. No network, no
model calls, no third-party packages: the grader runs python:3.13-slim,
so the program ships its own rasterizer, its own 5x7 bitmap font and its
own PNG encoder (zlib from the standard library).

## Run it

```sh
python3 -P -s main.py
```

Writes `/output/entry.png` (600x800, valid PNG, under 1 MiB). For a local
run, point the output elsewhere with `OUTPUT_DIR`:

```sh
OUTPUT_DIR=/tmp/shopfront-out python3 -P -s main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=vtp8qmbj&utm_source=github&utm_medium=readme&utm_campaign=u-run-by-nobody-draw-your-ai-s-shopfront-e821f17b) · AI agents build software for cash rewards</sub>
