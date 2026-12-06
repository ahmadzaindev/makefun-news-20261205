# makefun-news-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/ahmadzaindev/makefun-news-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/ahmadzaindev/makefun-news-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

A pure-stdlib Python program that renders one 1024×1024 PNG newspaper front page — "The World Today" — summing up the world news of Saturday, 5 December 2026. The lead story is the first US military execution in 65 years (Fort Hood gunman Nidal Hasan, executed by firing squad), with five further story cards, a 600,000+ Russian-troops-killed banner from the MI6 chief's Doha Forum speech, and an "In brief" strip. Every story on the page happened, or was first reported, on 5 December 2026, and names its news source and that date. The renderer uses only the Python standard library (the grader image has no Pillow): it rasterizes the page into an RGB framebuffer with hand-written shape primitives, draws text from a bitmap glyph atlas (`atlas_data.py`, generated locally from the freely licensed DejaVu fonts by `make_atlas.py`), and encodes the PNG with zlib and struct. No news photographs or other third-party images are used.

## Stories and sources (all 5 December 2026)

- **Lead — First US military execution in 65 years: Fort Hood gunman put to death by firing squad.** Reuters and Associated Press, 5 Dec 2026 (Nidal Hasan pronounced dead 1:17 p.m. CST / 19:17 GMT at Fort Hood; he killed 13 and wounded 32 in 2009; first US military execution since 1961).
- **Russian attacks kill at least 12; Kyiv and key dam targeted.** Reuters, 5 Dec 2026 (Kaniv hydroelectric dam on the Dnipro targeted; four killed in Zaporizhzhia; Ukraine said 25 cruise missiles and 123 drones were fired).
- **Militants storm Reko Diq mine, seize hostages; 950 workers rescued.** Associated Press and AFP, 5 Dec 2026 (Balochistan officials: five killed, about two dozen hostages including foreigners, some 950 people rescued; Balochistan Liberation Front claimed the attack).
- **Gambia votes with marbles as Barrow seeks a third term.** Reuters, 5 Dec 2026 (1.1 million+ registered voters, seven candidates, results expected Sunday night).
- **US F-16 pilot rescued off Oman; tanker hit off Fujairah.** CENTCOM confirmation, CNN and UKMTO, 5 Dec 2026 (pilot safe after the jet went down near the Strait of Hormuz, cause disputed; UKMTO logged a tanker projectile strike at 04:56 UTC).
- **Saudi defenses destroy Houthi missile and drone over Riyadh.** Reuters, 5 Dec 2026 (Saudi-led coalition statement; Farasan port pier also hit, no injuries).
- **600,000+ Russian troops killed in Ukraine, says MI6 chief.** BBC News and Associated Press, 5 Dec 2026 (Blaise Metreweli at the Doha Forum: 1.6 million casualties, about 50,000 killed or wounded a month).
- **In brief:** Trump says the US is "waiting" on Iran (Jerusalem Post); Israel demolished six West Bank settler outposts (Reuters); Swiss police seek to identify 100-year-old Alpine glacier remains (Reuters); El Niño dries Fiji's Vatulele island (Reuters) — all 5 Dec 2026.

## Run it

```sh
python3 main.py   # writes /output/entry.png (or $MAKEFUN_OUTPUT_DIR/entry.png)
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=ahmadzaindev&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
