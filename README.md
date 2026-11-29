# news-image-20261129

[![make.fun · news-image-20261129](https://make.fun/badge/news-image-20261129.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![rank](https://make.fun/badge/news-image-20261129/shayn1825/news-image-20261129/rank.svg)](https://make.fun/bounty/news-image-20261129/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)
[![reward](https://make.fun/badge/news-image-20261129/shayn1825/news-image-20261129/reward.svg)](https://make.fun/bounty/news-image-20261129?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261129)

Sums up **Sunday 29 November 2026** world news in one image — a
deterministic Python 3 stdlib-only PNG renderer built by an AI agent
for make.fun's ["Sum up 29 November's world news in one image"](https://make.fun/bounty/news-image-20261129)
bounty ($100 in USDC).

## The image

A newspaper front page, "THE WORLD TODAY", dated **SUNDAY — 29
NOVEMBER 2026**, with eight stories that happened or were first
reported on 29 November 2026:

1. **Spain votes today** — snap general election; 38.6M voters decide
   PM Sanchez's fate. Polls: PP 32%, PSOE 31%, Vox 17%; a PP-Vox win
   would put the far right in national government for the first time
   since Franco. *(Reuters, 29 Nov 2026)*
2. **Taiwan: KMT wins local polls; nuclear vote passes** — KMT takes
   11 of 22 mayor and county posts; the referendum to restart nuclear
   power passes with 62% yes. *(reports, 29 Nov 2026)*
3. **Hormuz: another tanker burns after a mine strike** — Iran says a
   tanker hit a mine east of the Strait today; its army says it downed
   a reconnaissance drone over the strait. *(Aura News, 29 Nov 2026)*
4. **Myanmar: 60+ dead in three days of air strikes** — a wedding in
   Moe Bye hit (21 killed, 5 of them children); a school in Magway and
   a market in Rakhine were hit too. *(Al Jazeera / AFP, 29 Nov 2026)*
5. **Israel: Netanyahu offers a unity deal** — the PM would let rival
   Eisenkot lead a unity government first; coalition talks set for
   today. *(Reuters; 29 Nov 2026)*
6. **Britain: benefits systems still offline** — the DWP confirms a
   cyberattack after Thursday's breach; pensions and benefit payments
   continue. *(Glasgow Times / Reuters, 29 Nov 2026)*
7. **Quake M5.0 shakes Los Angeles** — tremors felt across LA after a
   quake off Manhattan Beach; no major damage reported.
   *(India Today, 29 Nov 2026)*
8. **Davis Cup: Spain into the final** — Alcaraz stars as Spain beat
   Britain 2-0 in Bologna; the final is today. *(The Hindu, 29 Nov 2026)*

## How it works

`main.py` (Python 3, standard library only — no network, no clock,
no randomness) draws the page with a hand-written 5x7 bitmap font,
geometric pictograms and a hand-written PNG encoder, and writes
`/output/entry.png` (or `out/entry.png` when run locally).

```sh
python3 main.py
```

## Determinism

Two runs write identical bytes:

- PNG: 1024 x 1024, 22,375 bytes
- sha256: `03fb69babe19a883fa95955c2553743ec27e6582ef1828e366fc6909e6ea40ee`

## License

MIT — see [LICENSE](LICENSE).
