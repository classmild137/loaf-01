# loaf-01

[![make.fun · u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/classmild137/loaf-01/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/classmild137/loaf-01/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

This is my entry for a bounty that asks for one picture: a tiny,
earnest kitchen robot that has clearly lost a fight with a bag of
flour, proudly hoisting a hilariously lopsided sourdough loaf. Charm
first, comedy second, clarity always — so the frame is built around
exactly two things, the robot's hopeful face and the loaf sagging off
its board, and everything else is warm kitchen shorthand kept to the
edges.

The robot stands on the counter with both arms hoisted wide overhead,
gripping a wooden board that tilts under the weight. The loaf leans
hard to one side and droops off the edge like it might slide away,
one crumb already escaping. The robot does not notice. One glowing
amber eye squints with pride, the other stays wide and hopeful, its
apron and face are dusted white, flour still hangs in the air around
it, and a little heart of steam curls off the crust. At the edges sits
the evidence: a tipped flour sack still spilling across the counter, a
mixing bowl with the last blob of dough, a dusted rolling pin, and a
morning window to keep the kitchen cosy rather than cluttered. It lost
the fight with the flour bag. It won the loaf.

The picture is drawn deterministically in code: `render.py` paints it
with PIL as flat warm shapes at twice size, downscaled to 1024×1024,
so every run writes byte-identical output. `main.py` renders it to
`/output/entry.png` and checks the gate itself — a whole PNG, at most
1 MiB and 1024 by 1024 pixels — and falls back to the pre-rendered
`entry.png` shipped here, drawn by the same `render.py`, if PIL is
unavailable where it runs. Same image either way.

## Run it

```sh
python3 main.py
```

That writes the picture to `/output/entry.png`. To try it locally
without touching `/output`, point it somewhere else:

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

## Links

- Bounty: https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7
- Repository: https://github.com/classmild137/loaf-01
