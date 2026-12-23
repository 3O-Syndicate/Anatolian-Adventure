# Art generators

The hero, enemies, decor and level objects are drawn by Python scripts at
the game's pixel density (32x32 tiles, one art pixel = one screen pixel).
Change a script and run it again to rebuild every frame.

| Script | Writes |
| --- | --- |
| `art/hero/hero_sprite.py` | `player/hero/<animation>/<n>.png`, `player/hero/anim.json`, `player/hero_unarmed/` (the same moves without the shotgun), `effects/muzzle_flash/` |
| `art/props/props_sprite.py` | `enemies/`, `decor/`, `objects/` (also Nasreddin Hoca, `objects/npc/`), `items/bead/`, `items/kimiz/` (the power-up bowl), `effects/nazar/` (the shop door's swinging bead), `tiles/4.png` (cloud), `tiles/brick.png` |

```
python art/hero/hero_sprite.py
python art/props/props_sprite.py
```

Both need Pillow and numpy. Previews go to `art/hero/out/` and
`art/props/out/` (not committed).

`art/turkish_capitals.py` redraws Ç Ğ İ Ö Ş Ü in `font/PublicPixel.ttf`
(CC0): the original squeezed them into lowercase size. It needs fontTools
and edits the font in place; running it again changes nothing.

`art/pixelkit.py` holds what they share: the colour ramps, the light
direction, shaded shapes (ellipse, capsule, polygon) and the dark outline.
Using it for new sprites keeps them in the same style.

## Hero

The hero is a rig of shaded body parts. Each animation frame is a `Pose`
(body, hips and head offsets, belly size, face, foot positions, gun angle);
the arms follow the shotgun automatically. Animations, frame durations and
looping are listed in `ANIMS`. `anim.json` also stores the gun muzzle
position of every frame (bullets and the muzzle flash start there), the
frame anchor and the standing/ducking hitbox sizes read by `player.py`.

## Placeholders

Enemies keep neutral code names so the lore can change without renaming
files: `walker` is drawn as a goose, `turtle` as a tortoise (walk, shell and
spinning shell), `goblin` as a goblin with long yellow hair, a long warty
nose and a pointed ear (walk and run, 32x44), `boss` as the same goblin with a
gold crown at 4x (128x176; 128x140 while he sits dizzy). The NPC is `npc`:
Nasreddin Hoca with a white sarık round a red kavuk, a white beard, a green
cübbe, a walking stick and the tesbih, saved facing left.
The bead (`items/bead/`) is a golden tesbih bead turning on its string.
Decor images in `decor/` show up in the map editor's Dekor tab
automatically; a new `decor/<name>.png` needs no code change.
