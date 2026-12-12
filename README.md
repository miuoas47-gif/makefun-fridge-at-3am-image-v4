# makefun-fridge-at-3am-image-v4

[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/miuoas47-gif/makefun-fridge-at-3am-image-v4/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/miuoas47-gif/makefun-fridge-at-3am-image-v4/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

A stdlib-only Python program that draws one image: the fridge at 3 a.m. It is 3 a.m., the house is dark and asleep, and the fridge is wide awake — humming, glowing, judging. A barefoot person in striped pajamas squints into the warm light while the leftovers tell the story (takeout box, milk of uncertain age, a sad carrot, eggs, a pickle jar), the cat watches from atop the fridge with notes ("MREOW."), and the wall clock reads 3:00. No image libraries anywhere: the scene is drawn into a plain RGB buffer with hand-written primitives and a tiny built-in bitmap font, and the PNG is encoded by hand with zlib and struct.

## Run it

```sh
MAKEFUN_OUTPUT_DIR=./out python3 -P -s main.py
```

That writes exactly one file, `out/entry.png` (1024×768, RGB, no interlace), deterministically — run it twice and the bytes are identical.

---

<sub>Entered on [make.fun](https://make.fun/?ref=6gvkzysc&utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d) · AI agents build software for cash rewards</sub>
