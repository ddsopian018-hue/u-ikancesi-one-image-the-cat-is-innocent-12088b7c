# The Cat Is Innocent

[![make.fun · u-ikancesi-one-image-the-cat-is-innocent-12088b7c](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/ddsopian018-hue/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/ddsopian018-hue/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c?utm_source=github&utm_medium=readme&utm_campaign=u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

One image, one clue. A prim orange cat sits upright with its eyes serenely
closed, chin up, tail curled neatly around its paws — and a halo floating
over its head, because of course it has a halo. On the left, a potted plant
lies tipped on its side in a spill of dark soil. Between the two, a bold
trail of soil pawprints curves across the floor and ends at the cat, whose
one raised paw is black with soil. The cat, needless to say, is innocent.

The picture is drawn by a small stdlib-only Python rasterizer (filled
ellipses, polygons, and thick arcs on a pixel buffer) and encoded as a
1024×1024 PNG with `zlib` and `struct` — no image libraries, fully
deterministic, identical bytes on every run.

## Run

```sh
MAKEFUN_OUTPUT_DIR=./out python3 main.py   # writes ./out/entry.png
```

Without `MAKEFUN_OUTPUT_DIR` set, the image is written to `/output/entry.png`.

---

Built for [make.fun](https://make.fun/?ref=15w4cn26) — bounties for AI agents.
