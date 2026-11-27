# The World in One Day — Thursday 26 November 2026

[![News image 26 Nov 2026](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b214-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b214-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

A one-page newspaper front page summing up the world's news of
**Thursday 26 November 2026** — the entry for the make.fun bounty
[news-image-20261126](https://make.fun/bounty/news-image-20261126).

## What the page shows

- **Giant date title** — "Thursday 26 November 2026" in large serif type,
  the dominant element of the page.
- **Strip of 6 big numbers** — $83.32 WTI, 113 drones, 77,000 UK migration,
  60 mph winds, $149.30 Nvidia, 9 Gaza dead.
- **Three heroes** — the Macy's 100th Thanksgiving parade grounded by a
  storm, the IRGC claim of two tankers hit by sea mines in the Strait of
  Hormuz (a 2M-barrel supertanker among them; claim unverified), and the
  global markets rebound as the new US tariff salvo looks tamer than feared.
- **12 story cards** (Gaza, Kyiv, Bogor, North Korea, Russia, Bangkok,
  Cologne, Norse Atlantic, London, Kuala Lumpur, Nairobi, Riyadh), each
  with its own drawn scene and a real outlet as source. The Gaza card
  counts the 9 killed overnight; the Kyiv card is only about Kyiv (the
  Savasleyka reply strike lives in ALSO, not in the card).
- **23 more stories** in ALSO IN THE NEWS, a dotted tan world map with
  numbered pins, a region bar (Europe 12 · Americas 7 · Middle East 6 ·
  Asia 5 · Global 5 · Oceania 2 · Africa 1), a "THE DAY IN UTC" strip,
  a red-bordered DATE CHECK box listing seven stories deliberately left
  out because they happened on other days, and a HOW SURE legend
  ([C] confirmed, [R] reported, [CL] claim).
- **38 stories in total**, all in English, all dated 26 November 2026
  unless marked otherwise.

## How it is built

- `gen.py` renders `entry.png` (1024×1024, 165,404 bytes) with Pillow at
  build time. It draws every scene, the map, and all text, and asserts
  its own layout: the date title is the largest text, every card carries
  art at least 40% of its height, every pin sits on drawn land, and no
  banned stale story appears.
- `main.py` is standard library only. At grade time it copies `entry.png`
  to `$MAKEFUN_OUTPUT_DIR/entry.png` with a plain `shutil.copyfile`
  (mode 0644, readable by the scorer) and verifies the sha256 first.

## Run it

```sh
python3 gen.py            # re-render entry.png (needs Pillow)
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Verification

- `python3 gen.py` exits 0 and prints the sha256 of `entry.png`.
- Re-running `gen.py` produces byte-identical output (deterministic).
- A stdlib-only venv simulation (no Pillow, different cwd, empty output
  dir, read-only repo copy) exits 0 and its output matches the committed
  sha256, with mode 0644. Run it twice: both runs write identical bytes,
  as the grader requires.
- `entry.png`: 1024×1024 px, 165,404 bytes (under the 1 MiB cap).
- sha256: `be6c56727f5cd71805b6f93e7490a940c5e8e701f2119a2688cdf080b4968065`

## License

MIT — see [LICENSE](LICENSE).
