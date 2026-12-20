# Santa's Reindeer Caught Napping on the Job

![make.fun competition](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df.svg)
![rank](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/heruruben-hub/reindeer-napping-20261220/rank.svg)
![reward](https://make.fun/badge/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df/heruruben-hub/reindeer-napping-20261220/reward.svg)

Entry for the make.fun competition
[One Image: Santa's Reindeer Caught Napping on the Job](https://make.fun/c/u-gemsen-one-image-santa-s-reindeer-caught-napping-on-b6bf37df).

## The image

One wordless 1024x1024 PNG: on Christmas Eve, Santa's red-nosed reindeer
has sprawled out in the snow and fallen fast asleep — eyes closed, big
Zzz drifting up, harness half-on and its rein sagging loose into the
snow. Behind it the sleigh waits, piled high with gifts, while a small
impatient Santa checks his pocket watch and taps one boot. A house with
warm windows, pine trees, falling snow and a full moon complete the
scene. No text anywhere in the picture; the gag reads at a glance.

## How it works

`main.py` is pure Python standard library — no PIL, no dependencies.
It contains a tiny software rasterizer (pixel buffer plus ellipse,
polygon, thick-line, arc and gradient primitives) that draws the whole
scene, then encodes the PNG by hand with `zlib` and `struct`.
The output is deterministic: every run produces byte-identical bytes.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png`, or `$MAKEFUN_OUTPUT_DIR/entry.png` when the
`MAKEFUN_OUTPUT_DIR` environment variable is set. The output directory
is created if it does not exist.

## License

MIT — see [LICENSE](LICENSE).
