# ORBIT — alien love drama (YouTube Shorts series)

Two planets share one sky: **Velora** (light and glass) and **Kharun** (stone and fire). Once every cycle a bridge of
floating rocks joins them for one night. The races have been at war for 300 years. Nyra and Torvak fall in love on the bridge.

## Files
| File | What it is |
|---|---|
| `orbit_kaggle.ipynb` | Realistic pipeline for Kaggle (GPU T4 ×2, Internet on): candidates → automatic curation → one LoRA per character → consistency test → keyframe → 3 s Wan 2.2 video at 1080×1920 |
| `prototype/render.py` | First 2D code-drawn test (characters as fixed "master assets") |
| `prototype/orbit_sample_3s.mp4` | Output of the 2D prototype |
| `SEASON1.md` | The full movie: 30 episodes in 3 acts |
| `episodes/ep01.json` | Episode 1 shot list (16 shots, ~54 s) — machine-readable, drives the production notebook |

## Locked character sheets (never change between episodes)

**Nyra (Veloran)** — 7 heads tall, slim, long neck · translucent pearl-white skin `#EEF4FF` · bald, three crystal ridges
from forehead to back of head · large almond solid-silver eyes `#C9D6E8`, no pupils · star-shaped glow on left collarbone ·
sleeveless pale-blue wrap robe `#9FC3E6` + silver star-map pendant.
Glow = emotion: calm white · happy/love gold `#FFD27A` · fear red `#FF5A5A` · sad deep blue `#3B5BDB`.

**Torvak (Kharunite)** — 8.5 heads tall, broad · dark basalt skin `#2B2B30` · ember cracks down both arms and across left
cheek (fixed pattern) · small deep-set orange eyes `#FF7A1A` · right horn broken, left intact · black obsidian chest
armour, red sash `#8B1E1E`, spear.
Embers = emotion: normal orange · anger yellow-white · **love blue `#4DA3FF`** · shame dim.

**Grusk** — knee-high to Torvak, round, six legs, one big eye, moss green `#6B8E23`; tilts sideways when confused.

**Elder Sirae** — Veloran, tall crystal crown-ridge, glow always steady white (hides emotion), white robe, gold collar.

**Commander Vossk** — Kharunite, both horns intact, scar over left eye, no ember cracks on burned right arm, grey armour.

## Production rules (the game method)
1. One master asset per character (LoRA for the realistic version), with all angles.
2. Never redesign a character per shot — only pose, scene and emotion change.
3. Emotion is a parameter (glow / ember colour), not a redesign.
4. Variations (cloak, wound) are additions on the same character.
5. Every character must be recognisable from its silhouette alone.

## Season 1 outline
1. Torvak finds an intruder on the bridge — it's Nyra, glowing red with fear. He lowers his weapon.
2. He lets her go. Grusk follows her home.
3. She returns Grusk; they talk through glow and ember, with no shared language.
4. They find a hidden cave halfway across the bridge.
5. Commander Vossk sees Torvak's embers burning blue.
6. Nyra learns the bridge is drifting — only a few cycles left.
- Mid-season twist: Elder Sirae's ancestors started the war to keep power on both worlds.
- Finale: the last bridge night — one of them must choose a world.
