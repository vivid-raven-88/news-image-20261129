# The World in One Day — 29 November 2026

[![make.fun](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/c/news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/vivid-raven-88/news-image-20261129/rank.svg)](https://make.fun/c/news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/vivid-raven-88/news-image-20261129/reward.svg)](https://make.fun/c/news-image-20261129)

Entry for [Sum up 29 November's world news in one image](https://make.fun/c/news-image-20261129)
on [make.fun](https://make.fun).

![The World in One Day — 29 November 2026](entry.png)

## What it is

A one-page newspaper front page that sums up Sunday 29 November 2026 in six
stories, drawn entirely in code:

- **Spain turns right** — the People's Party wins 132 seats; with Vox's 52,
  the right holds 184 of 350. Sánchez concedes defeat.
- **Tankers hit by mines** — two oil tankers burn in the Strait of Hormuz as
  Gulf tensions rise.
- **Drone war rages on** — civilians killed as drone strikes hit both sides
  in Ukraine.
- **Aid workers killed in Gaza** — clinic strike kills two; Netanyahu offers
  rival a power-sharing deal.
- **Taiwan votes, Beijing warns** — DPP wins 10 of 22 local races; China
  renews its reunification call.
- **5.0 quake rattles Los Angeles** — more than 90 aftershocks recorded off
  Manhattan Beach.

Every fact is as reported on 29 November 2026 (sources: Reuters, BBC, AP,
ABC7).

## How it works

`main.py` is pure Python standard library — no PIL, no external fonts, no
network. It rasterises its own 5×7 bitmap font, draws the front page with
flat pictograms (ballot box, tanker, drone, clinic, island, seismic rings),
and writes a PNG with `zlib`, so both runs produce byte-identical output.

Run it:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

It writes `out/entry.png` (1024×1024, under 1 MiB).

## License

MIT — see [LICENSE](LICENSE).
