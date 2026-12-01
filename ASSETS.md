# Assets

One row per asset. Source: script / Meshy / fal. Status: needed / placeholder / done.
Owner: the assets session (`tools/blender/`, `assets/`, `reference-images/`). Style rules and palette: `reference-images/STYLE.md`.

## How to build

```
py tools/blender/build.py            # everything (about 40 s)
py tools/blender/build.py kit props  # just some libraries
```

Each `tools/blender/<lib>_build.py` writes `assets/models/<lib>.glb`, a contact sheet `reference-images/previews/<lib>_sheet.png` for review, and `reference-images/previews/<lib>/manifest.json` (every piece's triangles, children and glTF bounds). The table at the bottom is regenerated from the manifests. Details: `tools/blender/README.md`.

## Contract with the game code (agreed through this file)

**Units and axes.** Metres, glTF Y-up. A piece's front faces glTF **+Z**, which is south (down the screen) on the Tiled map. Tiled cell (col, row) → world `(col + 0.5, 0, row + 0.5)`. Rotations are about Y, and three.js `rotation.y = +90°` turns a piece's +X (east) to −Z (north).

**One GLB per library, one top-level node per piece.** Every piece sits at the origin of its file, so load the file once, find the node by name (`gltf.scene.getObjectByName('wall_full_int')`) and clone or instance it. A piece with several materials loads as a Group of Meshes: make one InstancedMesh per child mesh. Every node carries glTF extras `rj_kind` (wall / doorway / window / door / floor / trim / ceiling / prop) and `rj_cells` ([w, d] footprint); three.js puts them in `userData`.

**Pivots.**
- Grid pieces: centre of their 1 m cell, on the floor.
- Multi-cell props: centre of their footprint, on the floor (`rj_cells` gives the footprint).
- Moving parts are child nodes whose origin is the hinge or swivel: `door_*_leaf` (hinge at x = −0.46, like the graybox leaf), `safe_door`, `van_door_l/r`, `security_camera_head`.
- Hideable parts are child nodes: `*_glass` (cut or smashed), `*_jewels` / `safe_loot` (bagged), `*_led` (set its material to `RJ_Danger` when alarmed).

**Heights, matching `src/tuning.ts`.** Walls are 3.0 m (`view.wallHeight`), the cutaway stub is 0.35 m (`view.wallStub`), door openings are 2.1 m (`doors.height`), and windows run from 0.9 m to 2.3 m. If tuning changes, change `H`, `LOW_H`, `DOOR_H`, `SILL` and `HEAD` at the top of `kit_build.py` and rebuild.

**Cutaway.** Every `*_full_*` piece has a `*_low_*` twin with the same footprint. Swap full → low, or keep the full piece and scale it on Y the way the graybox does: pieces are flat-coloured, so a Y squash looks fine. Hide door leaves (or scale them too) in cut-away cells.

**Materials.** Only shared `RJ_*` materials ship (list in `STYLE.md`). `RJ_Glass` is alpha-blended. `RJ_Sodium`, `RJ_Screen`, `RJ_Danger` and `RJ_Ok` are emissive. Metalness stays ≤ 0.35 because the game has no environment map.

**Compression.** Every GLB is meshopt-compressed (`EXT_meshopt_compression`) by Blender's own exporter through `rj.COMPRESS`; set `RJ_MESHOPT=0` to export raw. The game's GLTFLoader already has three's `MeshoptDecoder` (`src/view/kit.ts`). Any loader that reads these files needs it too. Compression is geometry-only (no quantization), so expect about 1.3× on characters and 2–2.5× on the kit and props.

## Tiled → kit mapping (levels/glint.tmj)

Walls, windows and doors are whole cells, the same as the graybox and the collision grid.

| Tiled | Kit piece | Rotation |
| --- | --- | --- |
| floor tile `floor_showroom` | `floor_showroom` | 0 |
| floor tile `floor_back` | `floor_lino` (offices), `floor_concrete` (safe room, closet, back hall) | 0 |
| floor tile `floor_sidewalk` | `floor_sidewalk` (+ `curb` on the row next to the street) | 0 |
| floor tile `floor_asphalt` | `floor_asphalt` | 0 |
| wall tile `wall` | `wall_full_ext` on the building's outer ring, `wall_full_int` inside | 0 |
| wall tile `window` | `window_full_ext`, or `window_shop_full` on the storefront row (y = 19) | 0 if wall neighbours are east/west, else 90° |
| door object | `doorway_full_int` / `_ext` + a leaf: `door_glass` (front_door), `door_metal` (safe_room_door, closet_door, back_door), `door_wood` (others) | same rule as windows |
| zone `restricted` | `trim_restricted` along each inside edge of the rect, `trim_restricted_corner` at inside corners | strip on the south edge at 0; −90° west, 180° north, 90° east |
| prop `counter` (9 × 1) | 9 × 1 m segments: `counter`, with `counter_glass` and one `counter_register` mixed in, and `counter_end` at both ends | 0 (customer side south) |
| prop `case` (1 × 1) | `display_case` → `display_case_smashed` / `display_case_empty` as it's looted; `display_case_tall` against walls | 0 |
| prop `desk` (3 × 1) | `desk_office` + `office_chair` | 0 |
| prop `security_desk` (2 × 1) | `security_desk` + `office_chair` | 0 (screens face north) |
| prop `safe` | `safe` | 0 (door south) |
| prop `van` (4 × 4 rect) | `van` at the rect centre | 0 (rear doors south, toward `van_drop`) |
| camera point | `security_camera` at the point, `rotation.y` from `yaw` | lens is +X at 0, which matches Tiled yaw 0 = east |
| code_note point | `sticky_note`, lifted to the surface height | any |
| bags | `bag_light` / `bag_medium` / `bag_heavy` (`userData.rj_weight`) | any |
| player / guards / civilians | `char_player`, `char_guard` (Meshy pilots), `char_civilian` (stand-in) | face +Z |

## Gear (weapons and gadgets): assets/models/gear.glb

Scripted, not generated: held objects need exact shapes. Everything is about 1.25× real size so it reads from the 55° camera. Look up pieces by name like the kit.
- **Held items** (`userData.rj_held`): `pistol_silenced`, `tranq_pistol`, `smg_compact`, `shotgun_pump`, `stun_baton`, `zip_ties`, `lockpick_kit`, `glass_cutter`, `body_bag_folded`, `keycard_cloner`, `mirror_kit`. **The origin is the right palm**, and the business end points **+Z** (forward). **To hold one, add it to the player's `hand_R_grip` node with an identity transform**: `player.getObjectByName('hand_R_grip').add(item)`, with no rotation and no scale fix. The grip node is measured from the Meshy hand: the origin is in the palm, the item points along the fingers tilted 30° forward (a relaxed low ready), the thumb side is up, and its world scale is 1. `hand_L_grip` mirrors it. **Close the hand while holding:** the player has blend shapes (glTF morph targets) `fist_R` and `fist_L` that curl the fingers around a gun-grip-sized cylinder centred on the grip node. Set `mesh.morphTargetInfluences[mesh.morphTargetDictionary.fist_R] = 1` on every player mesh that has it while the right hand holds something (and `fist_L` for a bag or second hand), and 0 otherwise. The Meshy rig has no finger bones, so this is a blend shape, not a pose. Renders: `reference-images/previews/meshy/held_*.png` (`*_hand*.png` are close-ups of the closed hand).
- **Sockets** are empty child nodes: `<piece>_muzzle` (shots, tracers, flash; also the baton tip, the cutter cup and the mirror face) and `<piece>_grip2` (left hand on `smg_compact`, `shotgun_pump`). Placed items have `<piece>_grip`, for carrying them in the hand.
- **Placed or thrown items** have their origin on the floor under their centre: `noisemaker`, `ecm_jammer`, `smoke_grenade`, `medkit`, `c4`, `keycard`, `body_bag` (2 × 1 cells, filled, lying down) and `thermal_drill` (1 × 2 cells, bit pointing +Z into the vault door).
- **Children:** `thermal_drill_bit` spins about Z. `c4_timer` is `RJ_Danger` (armed; pulse it). `ecm_jammer_led` is `RJ_Ok` while jamming. `keycard_cloner_card` slides out when a copy is made.
- Red appears only on the armed C4 timer. The medkit cross and the baton electrodes are teal.

## Masks: assets/models/masks.glb

The five masks in `src/data/loadout.ts`, each fitted to the Meshy player's face: `mask_regular`, `mask_rumor`, `mask_suit`, `mask_objector`, `mask_headline` (`userData.rj_mask` holds the loadout id). Each has one painted 512 px texture, material `RJ_Lacquer_<id>`. The Suit adds gold glasses and The Headline a raised fold. They are 305–449 triangles each.
- **Space:** the character's model space (rest pose, feet at 0, facing +Z), so a mask sits exactly over the face. `userData.rj_bone = "Head"`.
- **Wear one:** `mask.applyMatrix4(sk.boneInverses[sk.bones.indexOf(head)]); head.add(mask);` where `head = player.getObjectByName('Head')`. Then hide the `RJ_Mask` mesh, so the texture mask under it doesn't peek through; `RJ_Face` stays as it is. Drop the colour tint, since the masks carry their own colours.
- **Show one alone** (a shelf, a card): use it as is and centre the camera on its bounds.
- The material names avoid the `RJ_Mask` prefix on purpose, so code that hides or tints `RJ_Mask*` leaves them alone.

## Vests: skinned into char_player.glb

The light and heavy vest are **part of `char_player.glb`**. They're extra skinned primitives that bend with the torso, weighted like the nearest body vertices. Every vest material starts with `RJ_Vest_light` or `RJ_Vest_heavy`; the heavy vest's straps and pouches are `RJ_Vest_heavy_Black` and so on.
- **Show or hide by material prefix.** Hide every mesh whose `material.name` starts with `RJ_Vest_` at load, then show the worn one's prefix. Don't attach anything; the skin does it.
- The vest runs from the belt line (about 0.82 m) to under the collar (1.24 m). Its shell is smoothed outward over the lapels, and it is skinned only to the spine, hips, neck and shoulder bones, so arm movement can't crush it.
- `vest_light` is a slim navy vest with straps over the shoulders and a zip (296 tris). `vest_heavy` is a plate carrier with plates, 3 mag pouches, a radio and shoulder pads (408 tris). The body plus one vest stays under the 8k character budget.
- `assets/models/vests.glb` is still built from the same scripts (model space, rigid) for showing a vest on its own. The worn version is the skinned one.

## Characters

Load `assets/models/char_<name>.glb`. It is the Meshy model when one exists (`char_player`, `char_guard` today), and otherwise a copy of the stand-in. Stand-ins are also kept as `standin_<name>.glb`. Either way:
- **Attach points by role.** The rig node carries `userData.rj_attach`, e.g. `{"hand_R": "RightHand", "hand_L": "LeftHand", "head": "Head", "spine": "Spine02", "hips": "Hips", "grip_R": "hand_R_grip", "grip_L": "hand_L_grip"}` on the Meshy player and `{"hand_R": "hand_R", ...}` on stand-ins. Do `obj.getObjectByName(attach.hand_R).add(gun)`.
- **Clips by name** through an `AnimationMixer`, from this set: `idle, walk, run, crouch_idle, crouch_walk, carry_walk, aim_shoot, hands_up, ziptied, interact`. Every character has at least `idle, walk, run, aim_shoot, hands_up`. A missing clip falls back to `idle`, never to the bind pose.
- Clone with `SkeletonUtils.clone`. Metres, feet at y = 0, facing +Z, no net root travel (the lint checks this).
- Meshy rigs are 24-joint Mixamo-style (`Hips`, `Spine`, `Spine01`, `Spine02`, `neck`, `Head`, `LeftArm`, `LeftForeArm`, `LeftHand`, …) with the bones stored in centimetres under a 0.01 scale. Use world positions, not raw bone `position` values.

Stand-in skeleton, for reference: `hips > spine > head`, `spine > upperarm_L/R > forearm_L/R > hand_L/R`, `hips > thigh_L/R > shin_L/R`. It has all 10 clips.

**Each Meshy character keeps its own Meshy rig. They are not retargeted onto the stand-in skeleton.** Clips retargeted onto a shared rig tear meshes (see the `opengame-characters` skill), so every Meshy figure plays library clips on the rig Meshy made for it. What stays stable for game code:
- **Clip names.** Each Meshy GLB will expose the same 10 names, renamed from Meshy's library actions at import.
- **Attach points by role, not by bone name.** Code asks for `attach('hand_R')` through a per-model map. The stand-in maps to `hand_R`; Meshy's rig has 24 joints, no fingers, and torso bones numbered in the opposite direction to Mixamo, so its map is filled in at import.
- **Same convention.** Metres, Y-up, facing +Z, origin at the feet, no root motion (the sim moves the root; clips only bob and sway).
- **Texture.** Meshy packs UV islands edge to edge, so a plain downsize bleeds the neighbouring island's colour over every seam (white lines on a black suit). The pilots are re-baked from the 2048 px source to 1024 px by `tools/blender/atlas.py` with 16 px gutters, linear sampling, and sliver islands widened to at least 3 px (`min_px`). A sliver covers no texel centre, so without widening it would get gutter colour. This happens before the mask split.

## Street block: assets/models/street.glb (owner: rj-street)

The Glint & Sons street around the shop: `tools/blender/street_build.py` builds the pieces, `tools/level/glint_street.py` places them in the `decor` layer of `levels/glint.tmj` (edit its tables and re-run; don't hand-edit the layer), and `src/view/street.ts` draws them.
- **Placement.** Decor objects have type `decor`, property `piece` (a street.glb or kit piece) and `rot` (degrees, three.js `rotation.y`, so 90 turns the front from south to east). A **rectangle** is solid (the sim reads it as a prop; `cover: true` on cars and dumpsters), a **point** isn't (litter, manholes), and a **polyline** repeats the piece every `step` m (road paint).
- **Buildings** (`bldg_*`, `rj_kind` building) are solid boxes with a street facade on -Y: lit shop windows (`RJ_WindowLit`, emissive), a striped awning, a sign child `<name>_sign`, flats above, a cornice, a parapet with an ink cap and rooftop clutter. The far-side row is placed rotated 180 and kept to one storey; `street.ts` squashes it like the cutaway while the player is on that side of the road. `bldg_rear_*` are the backs of the next street's buildings, used as backdrop.
- **Draw calls.** `street.ts` merges everything static per material, and every flat-coloured opaque material into one vertex-coloured material: ~45 draws (main and shadow pass) and ~67k triangles for ~120 objects plus the off-map street. Light pools under streetlights and lit windows are one instanced additive draw (no real lights).
- **Palette.** New `PAL`/`MATS` entries (`plum`, `sage`, `slate_blue`, `terracotta`, `stucco`, `stucco_light`, `brick_dark`, `roof`, `paint_white`, `paint_yellow`, `mustard`, `window_lit`) are listed in `reference-images/STYLE.md`. No reds: hydrants are mustard, tail lights are navy, barricades are white and navy.

## Third Most Trusted Bank: assets/models/bank.glb (owner: rj-street)

Ground floor only (the design's second floor comes later, if the first plays well). `tools/blender/bank_build.py` builds the bank's own pieces, `tools/level/bank_map.py` writes the whole of `levels/bank.tmj` (edit its tables and re-run; the map is generated, so don't hand-edit it), and the game loads it as the `bank` job (`src/data/jobs.ts`).
- **Pieces.** Floors `floor_bank` (white marble, green diamonds) and `floor_vault` (steel plate), placed by tile name like the kit floors. `sign_bank` over the front door. The vault door `door_vault` brings its own steel doorway; the game uses it for any door with `vault: true`. Lobby: `teller_window`, `teller_window_bell`, `teller_end`, `bank_bench`, `check_desk`, `stanchion`/`stanchion_end`, `queue_sign`, `rug_bank`, `floor_seal`, `atm`, `brass_lamp`, `wall_clock`, `bank_partition`, `entry_mat`, `bank_lantern`. Back rooms: `vault_shelf`, `deposit_wall`, `server_rack`, `cash_trolley`. Desks, chairs, plants and cabinets come from props.glb; the street from street.glb.
- **Loot.** Props of type `loot_cash` (medium bag), `loot_gold` (heavy), `loot_box` (light: deposit boxes) and `loot_drive` (light: the server drive) use the piece of the same name; its child `<type>_loot` hides once bagged. Rules live in `src/sim/loot.ts` (`LOOT_PILES`). Floor 1 holds $340k: vault 4 × $30k cash + 2 × $45k gold, deposit boxes $28k plus the manager's own box $20k, the server drive $15k.
- **Budget.** 28 pieces of 10 to 1.5k triangles (the sign is the biggest), 245 KB on disk. In game at the default zoom: ~299k triangles including the shadow pass, ~560 draw calls, 2.6 ms a frame on the dev machine. The civilians were halved to ~3.1k triangles (`civs_build.py`, `RJ_CIV_DECIMATE=0.5`) and characters are now frustum-culled (padded bind-pose sphere in `kit.ts`), which also took Glint from 274k to 199k.
- **Palette.** New `marble_green`, `marble_green_dark`, `brass`, `velvet_green` (`MarbleGreen`, `MarbleGreenDark`, `Brass`, `VelvetGreen`) in `reference-images/STYLE.md`. Brass is the bank's gold, so no amber hatch is used outside restricted trim.

### Meshy civilians: estimate and spend

From the pilots' actual charges: preview 5 + textured refine 10 + rig 5 (walk and run come free with the rig) + `idle` 3 + `ziptied` 3 = **26 credits per character**. `hands_up` and a `cower` pose are scripted on each figure's own rig for free, as for the pilots. Cast of 10 (clerk, manager, 4 customers, 4 street pedestrians; mixed ages, builds and outfits) = **260 credits**, bought previews first (50) so shapes are checked before anything is refined. Kyle OK'd a cap of 450 total on Nov 21 (was 150). **Bought Nov 21: 50 jobs, 260 credits charged, exactly the estimate; balance 776.** Run `py tools/gen/civ_batch.py <stage> --buy` per stage (preview, refine, rig, idle, ziptied); it reads task ids from `jobs.jsonl`, skips finished jobs and polls interrupted ones instead of buying again. `py tools/gen/civ_batch.py evidence` prints the evidence rows below. `tools/blender/civs_build.py` imports them as `char_civ_<name>.glb` (512 px texture re-baked with 8 px gutters between UV islands by `tools/blender/atlas.py`, because Meshy packs islands edge to edge and a plain downsize bleeds neighbouring colours over every seam; own rig, clips idle, walk, run, hands_up, ziptied and a scripted `cower`), and `src/view/kit.ts` casts them by Tiled name (`CAST`). Previews of each pose: `reference-images/previews/civs/`.

## Sponsor tools and evidence (OpenGame tracks: Meshy, fal, ElevenLabs)

The entry form asks for evidence of what each sponsor tool produced, so every generated file gets a row here, plus a line in the spend ledger (`tools/gen/spend.jsonl`, written **before** each paid call). Generation runs on Kyle's machine with keys from the environment (`MESHY_API_KEY`, `FAL_KEY`). Keys never go in the repo or the game, and only finished files ship.

| Tool | Used for | Status | Caps (set by Kyle) |
| --- | --- | --- | --- |
| Meshy | Player, guards, police ×3, civilians, staff, the Accountant, Dot | Civilian cast of 10 done (rj-street, 260 credits). Pilots done through the API: player and guard textured, rigged and animated (`char_player.glb`, `char_guard.glb`), waiting on Kyle's in-game review before the batch. | 450 credits total (pilots 64 + civilians 260 used), 100-credit reserve; balance 776 |
| fal | Concept art, model sheets, item icons, posters, title and cover art | Waiting on Kyle's go-ahead | not set |
| ElevenLabs | Voices, SFX, music (audio session) | not started here | not set |

**Meshy plan (`opengame-assets` / `opengame-characters`):**
1. A canon sheet per character first: a front/side A-pose turnaround in our style (chunky, slightly big head and hands, close-fitting clothes, arms well out from the body, no long coats). Look at it before buying any mesh.
2. **Pilot two bodies end to end** before any batch: the player (masked, suit) and a guard (heavier build, cap). Mesh at a set polycount (target 5–8k triangles), then clean, rig, add clips, then check them in the game from the 55° camera beside the canon sheet.
3. Pick clips by **id** from Meshy's library after watching the preview, because names mislead. Check that the library covers our 10 clips. Carry, hands-up and zip-tied are the doubtful ones; anything missing gets a scripted clip on that figure's own rig.
4. Every job is recorded (request, job id, file hash) and downloaded right away, because Meshy deletes results after 3 days. A timeout is recovered by polling the job id, never by buying again.
5. Only then the batch: police ×3, civilians and staff, the Accountant, Dot.

Generated-file evidence (one row per file: tool, model version, job id, date, cost, used as):

| File | Tool | Job id | Date | Cost | Used as |
| --- | --- | --- | --- | --- | --- |
| `assets/gen/meshy/pilot-player-preview_glb.glb` | Meshy text-to-3d preview, meshy-6-lite | `01a1ef58-8969-7056-8352-1bfbfdbea4cf` | 2026-11-18 | 5 credits | Player pilot, untextured shape check (7,261 tris, A-pose) |
| `assets/gen/meshy/pilot-guard-preview_glb.glb` | Meshy text-to-3d preview, meshy-6-lite | `01a1ef5a-7457-740d-bff1-635148f4e37b` | 2026-11-18 | 5 credits | Guard pilot, untextured shape check (7,247 tris, A-pose) |
| `assets/gen/meshy/pilot-player-refine_glb.glb` | Meshy text-to-3d | `01a1ef65-da8b-73ec-bf57-e7d9aceed677` | 2026-11-18 | 10 credits | Player pilot: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/pilot-guard-refine_glb.glb` | Meshy text-to-3d | `01a1ef66-8dba-7475-bdcb-c9627927bf38` | 2026-11-18 | 10 credits | Guard pilot: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/pilot-player-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/pilot-player-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/pilot-player-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ef67-4844-7524-81ea-d7b61da92bec` | 2026-11-18 | 5 credits | Player pilot: auto-rig at 1.8 m, plus the free walk and run clips |
| `assets/gen/meshy/pilot-guard-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/pilot-guard-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/pilot-guard-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ef67-ab2c-71f6-b63c-8f6dfc9c91cd` | 2026-11-18 | 5 credits | Guard pilot: auto-rig at 1.8 m, plus the free walk and run clips |
| `assets/gen/meshy/pilot-player-idle_animation_glb_url.glb` | Meshy animations | `01a1ef68-dc07-707a-b645-02c192b4e4b6` | 2026-11-18 | 3 credits | Player pilot: `idle` clip (library action 0) |
| `assets/gen/meshy/pilot-player-crouch_walk_animation_glb_url.glb` | Meshy animations | `01a1ef69-26da-75c0-8ea3-9e9d64fc58cc` | 2026-11-18 | 3 credits | Player pilot: `crouch_walk` clip (library action 524) |
| `assets/gen/meshy/pilot-player-aim_shoot_animation_glb_url.glb` | Meshy animations | `01a1ef69-58cb-76e5-8286-10593b4bc56c` | 2026-11-18 | 3 credits | Player pilot: `aim_shoot` clip (library action 234) |
| `assets/gen/meshy/pilot-player-interact_animation_glb_url.glb` | Meshy animations | `01a1ef69-86a8-769f-8bd0-68d8fb2d2d04` | 2026-11-18 | 3 credits | Player pilot: `interact` clip (library action 165) |
| `assets/gen/meshy/pilot-guard-idle_animation_glb_url.glb` | Meshy animations | `01a1ef69-b46f-715b-9fd7-f24f57357782` | 2026-11-18 | 3 credits | Guard pilot: `idle` clip (library action 0) |
| `assets/gen/meshy/pilot-guard-aim_shoot_animation_glb_url.glb` | Meshy animations | `01a1ef69-e39d-775b-b444-03082039fbe9` | 2026-11-18 | 3 credits | Guard pilot: `aim_shoot` clip (library action 234) |
| `assets/gen/meshy/pilot-guard-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ef6a-127e-71aa-bf88-7867aab8d714` | 2026-11-18 | 3 credits | Guard pilot: `ziptied` clip (library action 363) |
| `assets/gen/meshy/pilot-player-carry_walk_animation_glb_url.glb` | Meshy animations | `01a1ef6a-6032-7561-994d-7078272906d4` | 2026-11-18 | 3 credits | Player pilot: `carry_walk` clip (library action 552) |
| `assets/gen/meshy/civ-clerk-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff0e-45b2-7179-b636-4faa94d6c1f6` | 2026-11-21 | 5 credits | Civilian `clerk`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-manager-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff0e-f73d-711c-a747-87466947c4fc` | 2026-11-21 | 5 credits | Civilian `manager`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-cust_elder-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff0f-7ba5-7401-a783-a993ebcf968f` | 2026-11-21 | 5 credits | Civilian `cust_elder`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-cust_young-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff0f-fe24-7044-80d7-f9efae32ce1e` | 2026-11-21 | 5 credits | Civilian `cust_young`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-cust_coat-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff10-8410-70e7-aa00-cb3e2b28dedf` | 2026-11-21 | 5 credits | Civilian `cust_coat`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-cust_suit-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff11-09a1-710a-a009-c568b714dbb6` | 2026-11-21 | 5 credits | Civilian `cust_suit`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-ped_teen-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff11-907c-7784-9215-c2af09e339dc` | 2026-11-21 | 5 credits | Civilian `ped_teen`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-ped_courier-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff12-1509-739e-bd82-d8872831f0d8` | 2026-11-21 | 5 credits | Civilian `ped_courier`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-ped_oldman-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff12-994a-7646-8f8f-8d9069af82da` | 2026-11-21 | 5 credits | Civilian `ped_oldman`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-ped_woman-preview_glb.glb` | Meshy text-to-3d preview | `01a1ff13-1f7d-7114-a878-34ce04106828` | 2026-11-21 | 5 credits | Civilian `ped_woman`: untextured shape check (meshy-6-lite) |
| `assets/gen/meshy/civ-clerk-refine_glb.glb` | Meshy text-to-3d | `01a1ff14-645a-7699-a0bc-97518d3b567b` | 2026-11-21 | 10 credits | Civilian `clerk`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-manager-refine_glb.glb` | Meshy text-to-3d | `01a1ff14-c11e-7614-b202-c5615b381959` | 2026-11-21 | 10 credits | Civilian `manager`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-cust_elder-refine_glb.glb` | Meshy text-to-3d | `01a1ff15-474b-74af-9765-bc57fc60f134` | 2026-11-21 | 10 credits | Civilian `cust_elder`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-cust_young-refine_glb.glb` | Meshy text-to-3d | `01a1ff15-f581-76f4-be75-d65523abc6cf` | 2026-11-21 | 10 credits | Civilian `cust_young`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-cust_coat-refine_glb.glb` | Meshy text-to-3d | `01a1ff16-7925-74cc-9246-8e2f14187347` | 2026-11-21 | 10 credits | Civilian `cust_coat`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-cust_suit-refine_glb.glb` | Meshy text-to-3d | `01a1ff16-d5e7-739e-8fe8-b0b5c9a53a2d` | 2026-11-21 | 10 credits | Civilian `cust_suit`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-ped_teen-refine_glb.glb` | Meshy text-to-3d | `01a1ff17-32e2-7119-9f90-159524490428` | 2026-11-21 | 10 credits | Civilian `ped_teen`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-ped_courier-refine_glb.glb` | Meshy text-to-3d | `01a1ff17-8fa1-71e3-951d-4f9a1414b9ef` | 2026-11-21 | 10 credits | Civilian `ped_courier`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-ped_oldman-refine_glb.glb` | Meshy text-to-3d | `01a1ff18-16d0-7132-96f3-d8b5eb9b4fc3` | 2026-11-21 | 10 credits | Civilian `ped_oldman`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-ped_woman-refine_glb.glb` | Meshy text-to-3d | `01a1ff18-7369-758f-90b1-7d0e48408933` | 2026-11-21 | 10 credits | Civilian `ped_woman`: textured mesh (meshy-6-lite, no PBR) |
| `assets/gen/meshy/civ-clerk-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-clerk-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-clerk-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-clerk-rig_running_glb_url.glb`, `assets/gen/meshy/civ-clerk-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff18-d084-721f-80e2-646426e7d01f` | 2026-11-21 | 5 credits | Civilian `clerk`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-manager-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-manager-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-manager-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-manager-rig_running_glb_url.glb`, `assets/gen/meshy/civ-manager-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff19-1299-73dd-b4b0-77513714613e` | 2026-11-21 | 5 credits | Civilian `manager`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-cust_elder-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-cust_elder-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-cust_elder-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-cust_elder-rig_running_glb_url.glb`, `assets/gen/meshy/civ-cust_elder-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff19-6284-762f-ab52-0e383171b2f9` | 2026-11-21 | 5 credits | Civilian `cust_elder`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-cust_young-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-cust_young-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-cust_young-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-cust_young-rig_running_glb_url.glb`, `assets/gen/meshy/civ-cust_young-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff19-d26b-739b-89a9-01cbc4650119` | 2026-11-21 | 5 credits | Civilian `cust_young`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-cust_coat-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-cust_coat-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-cust_coat-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-cust_coat-rig_running_glb_url.glb`, `assets/gen/meshy/civ-cust_coat-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff1a-1050-70b5-a87c-0d3cc52d83b7` | 2026-11-21 | 5 credits | Civilian `cust_coat`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-cust_suit-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-cust_suit-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-cust_suit-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-cust_suit-rig_running_glb_url.glb`, `assets/gen/meshy/civ-cust_suit-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff1a-4b80-7620-b9e2-bbb2c01d1694` | 2026-11-21 | 5 credits | Civilian `cust_suit`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-ped_teen-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-ped_teen-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-ped_teen-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-ped_teen-rig_running_glb_url.glb`, `assets/gen/meshy/civ-ped_teen-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff1a-a13c-72a5-ad8e-af24d9eaa2a9` | 2026-11-21 | 5 credits | Civilian `ped_teen`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-ped_courier-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-ped_courier-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-ped_courier-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-ped_courier-rig_running_glb_url.glb`, `assets/gen/meshy/civ-ped_courier-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff1a-de1a-7305-b658-6fc6faa5f79c` | 2026-11-21 | 5 credits | Civilian `ped_courier`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-ped_oldman-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-ped_oldman-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-ped_oldman-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-ped_oldman-rig_running_glb_url.glb`, `assets/gen/meshy/civ-ped_oldman-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff1b-1d87-7256-b946-10d8139f0c6f` | 2026-11-21 | 5 credits | Civilian `ped_oldman`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-ped_woman-rig_rigged_character_glb_url.glb`, `assets/gen/meshy/civ-ped_woman-rig_walking_glb_url.glb`, `assets/gen/meshy/civ-ped_woman-rig_walking_armature_glb_url.glb`, `assets/gen/meshy/civ-ped_woman-rig_running_glb_url.glb`, `assets/gen/meshy/civ-ped_woman-rig_running_armature_glb_url.glb` | Meshy rigging | `01a1ff1b-5909-76f6-9ab3-43ed702d2496` | 2026-11-21 | 5 credits | Civilian `ped_woman`: auto-rig, plus the free walk and run clips |
| `assets/gen/meshy/civ-clerk-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1b-9555-7018-a7fd-0d5045ef3acd` | 2026-11-21 | 3 credits | Civilian `clerk`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-manager-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1b-c1a3-7413-bbbd-0336b787fa2d` | 2026-11-21 | 3 credits | Civilian `manager`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-cust_elder-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1b-ed85-7488-a26c-7e6fe2ffa195` | 2026-11-21 | 3 credits | Civilian `cust_elder`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-cust_young-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1c-195b-7290-98dd-5c771a82fa42` | 2026-11-21 | 3 credits | Civilian `cust_young`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-cust_coat-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1c-45eb-71a6-808f-81cbb0dcca0a` | 2026-11-21 | 3 credits | Civilian `cust_coat`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-cust_suit-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1c-72d7-7524-94ee-ece3291ebce4` | 2026-11-21 | 3 credits | Civilian `cust_suit`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-ped_teen-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1c-9e9b-7046-85c2-d97b47259bc5` | 2026-11-21 | 3 credits | Civilian `ped_teen`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-ped_courier-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1c-caa2-7435-9f1b-bcfe99f256ce` | 2026-11-21 | 3 credits | Civilian `ped_courier`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-ped_oldman-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1c-f6d7-75a3-8e14-303816fc0732` | 2026-11-21 | 3 credits | Civilian `ped_oldman`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-ped_woman-idle_animation_glb_url.glb` | Meshy animations | `01a1ff1d-2384-7331-bf45-a6bf294e4065` | 2026-11-21 | 3 credits | Civilian `ped_woman`: `idle` clip (library action 0) |
| `assets/gen/meshy/civ-clerk-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1d-5268-73a4-a7b3-fd9995859fd2` | 2026-11-21 | 3 credits | Civilian `clerk`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-manager-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1d-7ed1-722a-aa71-b9342ffd67e8` | 2026-11-21 | 3 credits | Civilian `manager`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-cust_elder-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1d-ab44-7537-a001-fd4d34eb0ced` | 2026-11-21 | 3 credits | Civilian `cust_elder`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-cust_young-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1d-d874-73ab-9ff0-34f7d83811bd` | 2026-11-21 | 3 credits | Civilian `cust_young`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-cust_coat-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1e-0491-7409-81d1-19f1ca85f1c8` | 2026-11-21 | 3 credits | Civilian `cust_coat`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-cust_suit-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1e-3494-7088-b322-23ddd9bc9508` | 2026-11-21 | 3 credits | Civilian `cust_suit`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-ped_teen-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1e-612f-7693-9019-02e986a6e553` | 2026-11-21 | 3 credits | Civilian `ped_teen`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-ped_courier-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1e-8d6a-71e7-b511-27ccd9a004b5` | 2026-11-21 | 3 credits | Civilian `ped_courier`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-ped_oldman-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1e-b9d9-7473-8b86-a2a3547fe867` | 2026-11-21 | 3 credits | Civilian `ped_oldman`: `ziptied` clip (library action 363) |
| `assets/gen/meshy/civ-ped_woman-ziptied_animation_glb_url.glb` | Meshy animations | `01a1ff1e-e682-710f-bbeb-e4047c8c2d28` | 2026-11-21 | 3 credits | Civilian `ped_woman`: `ziptied` clip (library action 363) |

## Asset table

<!-- RJ-TABLE:BEGIN (generated by tools/blender/assets_table.py) -->
| Asset | Source | Status | Path | Notes |
| --- | --- | --- | --- | --- |
| `wall_full_int` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 18 tris. one wall cell (plaster). |
| `wall_low_int` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 18 tris. one wall cell (plaster). |
| `wall_full_ext` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 18 tris. one wall cell (brick, building exterior). |
| `wall_low_ext` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 18 tris. one wall cell (brick, building exterior). |
| `doorway_full_int` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 102 tris. door cell: lintel 2.1-3.0 m over a 1 m opening, passage along Z. |
| `doorway_low_int` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 10 tris. door cell: lintel 2.1-3.0 m over a 1 m opening, passage along Z; low = threshold only. |
| `doorway_full_ext` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 102 tris. door cell: lintel 2.1-3.0 m over a 1 m opening, passage along Z. |
| `doorway_low_ext` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 10 tris. door cell: lintel 2.1-3.0 m over a 1 m opening, passage along Z; low = threshold only. |
| `window_full_int` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 78 tris. window cell: sill 0.9 m, head 2.3 m; child glass is hideable (smashed). Children: `window_full_int_glass`. |
| `window_low_int` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 10 tris. window cell: sill 0.9 m, head 2.3 m; child glass is hideable (smashed). |
| `window_full_ext` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 78 tris. window cell: sill 0.9 m, head 2.3 m; child glass is hideable (smashed). Children: `window_full_ext_glass`. |
| `window_low_ext` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 10 tris. window cell: sill 0.9 m, head 2.3 m; child glass is hideable (smashed). |
| `window_shop_full` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 46 tris. storefront cell: glass 0.35-2.5 m, gold mullion; child glass hideable. Children: `window_shop_full_glass`. |
| `window_shop_low` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 6 tris. storefront cell: glass 0.35-2.5 m, gold mullion; child glass hideable. |
| `door_wood` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 138 tris. staff / office door; child 'door_wood_leaf' hinges at x=-0.46 (rotate about Y to open), like the graybox leaf. Children: `door_wood_leaf`. |
| `door_metal` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 148 tris. security closet / safe room door; child 'door_metal_leaf' hinges at x=-0.46 (rotate about Y to open), like the graybox leaf. Children: `door_metal_leaf`. |
| `door_glass` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 138 tris. shop entrance, gold frame; child 'door_glass_leaf' hinges at x=-0.46 (rotate about Y to open), like the graybox leaf. Children: `door_glass_leaf`. |
| `floor_showroom` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `floor_marble` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `floor_wood` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `floor_carpet` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `floor_concrete` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `floor_lino` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `floor_sidewalk` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `floor_asphalt` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad at y=0; texture tiles seamlessly across cells. |
| `ceiling` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. 1 x 1 m quad facing down at y=3.0; hide it for the top-down camera. |
| `curb` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 6 tris. sidewalk-to-road edge along the cell's south (+Z) edge, 0.15 m high; lay on the sidewalk row. |
| `trim_restricted` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 20 tris. hatched strip on the cell's south (+Z) edge, inside the restricted side; rotate per edge. |
| `trim_restricted_corner` | script `tools/blender/kit_build.py` | done | `assets/models/kit.glb` | 2 tris. fills the SW corner where two strips meet (inner corners). |
| `security_camera` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 130 tris. pivot on the floor under the swivel; child 'security_camera_head' swivels about Y at y=2.45, lens looks +X (east) at rotation 0 (= Tiled yaw 0); 'security_camera_led' is RJ_Ok, set it to RJ_Danger when it sees you. Children: `security_camera_head`, `security_camera_led`. |
| `keypad` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 156 tris. number pad; pivot = centre of the wall cell it hangs on, panel on the -Y (south) face at 1.25 m; child 'keypad_led' starts RJ_Ok (swap to RJ_Danger on a wrong code). Children: `keypad_led`. |
| `card_reader` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 48 tris. keycard slot (bank); pivot = centre of the wall cell it hangs on, panel on the -Y (south) face at 1.25 m; child 'card_reader_led' starts RJ_Ok (swap to RJ_Danger on a wrong code). Children: `card_reader_led`. |
| `junction_box` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 254 tris. wall-mounted camera junction box. Origin on the floor at the WALL SURFACE under the box; the box sits against the wall on +Y (Blender) and faces -Y = glTF +Z, so rotate it to face away from the wall. Children: junction_box_door (hinged on its left edge, rotate about Y to open), junction_box_wire (the teal camera cable: hide it once cut), junction_box_led (RJ_Ok; set RJ_Danger when tampered). Conduit runs up the wall to the ceiling. Children: `junction_box_door`, `junction_box_led`, `junction_box_wire`. |
| `safe` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 326 tris. back-room safe, door faces south; child 'safe_door' hinges at the front-left corner (rotate about Y, negative = open outward to the left); 'safe_loot' hides once bagged. Children: `safe_door`, `safe_loot`. |
| `bag_light` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 112 tris. duffel, long axis X, pivot on the floor under its centre; jewelry: 90% speed, sprint ok, throw 6 m. |
| `bag_medium` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 112 tris. duffel, long axis X, pivot on the floor under its centre; cash: 75% speed, no sprint, throw 4 m. |
| `bag_heavy` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 112 tris. duffel, long axis X, pivot on the floor under its centre; gold / paintings: 60% speed, throw 3 m. |
| `van` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 412 tris. Dot's van: nose north (-Z), rear doors south (+Z) toward the drop zone; children 'van_door_l'/'van_door_r' hinge at the rear corners (rotate about Y); fits the 4 x 4 Tiled rect lengthwise with room to spare. Children: `van_door_l`, `van_door_r`. |
| `desk_office` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 238 tris. owner's desk, 3 x 1 cells (matches Tiled 'desk'); front = customer side (south), chair side north. |
| `security_desk` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 134 tris. security monitors, 2 x 1 cells; guard sits on the north side facing the screens; the screens (RJ_Screen) face north. |
| `office_chair` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 196 tris. faces south (-Y blender / +Z glTF); swivel freely. |
| `filing_cabinet` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 98 tris. 0.5 x 0.6, drawers face south. |
| `bookshelf` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 498 tris. 1 x 0.35 m, open side south. |
| `plant` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 104 tris. potted plant, 0.4 m pot. |
| `lamp_ceiling` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 68 tris. hanging pendant, pivot on the floor under it, shade bottom at 2.25 m; RJ_Sodium is emissive. |
| `trash_bin` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 36 tris. 0.3 m bin. |
| `sticky_note` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 36 tris. the safe code: an 8 cm note lying flat at y=0.002; lift it onto a desk/counter top in code (set position.y to the surface height). |
| `water_cooler` | script `tools/blender/props_build.py` | done | `assets/models/props.glb` | 48 tris. break-room filler. |
| `display_case` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 600 tris. 1 x 1 cell glass case on a teal plinth; children _glass and _jewels. Children: `display_case_glass`, `display_case_jewels`. |
| `display_case_smashed` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 487 tris. after the glass is smashed (loud) or cut: jagged glass stubs, shards on the floor; _jewels child still there until bagged. Children: `display_case_smashed_glass`, `display_case_smashed_jewels`. |
| `display_case_empty` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 152 tris. looted: intact glass, bare velvet. Children: `display_case_empty_glass`. |
| `display_case_tall` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 1192 tris. wall-standing case, back to the north wall; children _glass and _jewels (3 shelves). Children: `display_case_tall_glass`, `display_case_tall_jewels`. |
| `counter` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 42 tris. 1 m segment of the sales counter (wood top); lay along X, customer side south; shoulder-height cover (1.0 m). |
| `counter_glass` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 408 tris. 1 m counter segment with a glass jewelry top; children _glass and _jewels. Children: `counter_glass_glass`, `counter_glass_jewels`. |
| `counter_register` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 88 tris. 1 m counter segment with the cash register (faces the staff side, north). |
| `counter_end` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 10 tris. end cap: a closed panel on the segment's +X (east) end; rotate 180 for the west end. |
| `sign_glint` | script `tools/blender/glint_build.py` | done | `assets/models/glint.glb` | 1504 tris. 'GLINT & SONS' fascia sign, 5 m wide; hang it on the storefront wall's south face above the door (pivot = cell centre at floor level, sign at 2.55-3.2 m). |
| `pistol_silenced` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 148 tris. pocket pistol with suppressor (start weapon); origin at the palm, muzzle +Z. Children: `pistol_silenced_muzzle`. |
| `tranq_pistol` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 174 tris. tranq pistol: teal grip panels, CO2 bulb under the barrel, dart in the muzzle. Children: `tranq_pistol_muzzle`. |
| `smg_compact` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 124 tris. compact SMG, two-handed: _grip2 on the foregrip, folded stock. Children: `smg_compact_grip2`, `smg_compact_muzzle`. |
| `shotgun_pump` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 176 tris. pump shotgun, two-handed: _grip2 on the wooden pump. Children: `shotgun_pump_grip2`, `shotgun_pump_muzzle`. |
| `stun_baton` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 136 tris. stun baton: silent melee takedown; electrodes are RJ_Ok (teal), not red. Children: `stun_baton_muzzle`. |
| `zip_ties` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 240 tris. bundle of 4 zip ties, loops lying flat so they read from above (held). |
| `lockpick_kit` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 204 tris. leather lockpick wallet, open, picks fanned out (held). |
| `noisemaker` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 116 tris. throwable noisemaker: a squat speaker puck, origin on the floor; _grip for carrying. Children: `noisemaker_grip`. |
| `glass_cutter` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 140 tris. suction-cup circle glass cutter (held, cup end forward). Children: `glass_cutter_muzzle`. |
| `body_bag_folded` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 36 tris. folded body bag, as carried (held). |
| `body_bag` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 100 tris. filled body bag lying on the floor, 2 x 1 cells; long axis X, origin on the floor. |
| `ecm_jammer` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 148 tris. ECM jammer placed on the floor; child ecm_jammer_led starts RJ_Ok (cameras and pagers off for 20 s). Children: `ecm_jammer_grip`, `ecm_jammer_led`. |
| `keycard_cloner` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 72 tris. handheld keycard cloner; child keycard_cloner_card slides out when a copy is made. Children: `keycard_cloner_card`. |
| `keycard` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 48 tris. bank keycard (the manager carries one): white card, teal stripe, gold chip; lies flat, origin under its centre. |
| `smoke_grenade` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 116 tris. smoke grenade canister, stands on its base; _grip for holding. Children: `smoke_grenade_grip`. |
| `medkit` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 54 tris. medkit case with a TEAL cross (red stays reserved for danger); stands on its base. Children: `medkit_grip`. |
| `c4` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 100 tris. C4 charge: two putty blocks, taped detonator; child c4_timer is RJ_Danger (armed = danger). Origin on the floor. Children: `c4_grip`, `c4_timer`. |
| `mirror_kit` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 136 tris. telescopic inspection mirror for bending laser beams (held); mirror face at the far end. Children: `mirror_kit_muzzle`. |
| `thermal_drill` | script `tools/blender/gear_build.py` | done | `assets/models/gear.glb` | 326 tris. thermal drill on its stand, ~1.1 m long, bit points +Z (into the vault door); child thermal_drill_bit spins about Z; the status screen (RJ_Screen) faces the back. Children: `thermal_drill_bit`. |
| `mask_regular` | script `tools/blender/masks_build.py` | done | `assets/models/masks.glb` | 305 tris. The Regular; wear on the Head bone (see masks_build.py). |
| `mask_rumor` | script `tools/blender/masks_build.py` | done | `assets/models/masks.glb` | 305 tris. The Rumor; wear on the Head bone (see masks_build.py). |
| `mask_suit` | script `tools/blender/masks_build.py` | done | `assets/models/masks.glb` | 417 tris. The Suit; wear on the Head bone (see masks_build.py). |
| `mask_objector` | script `tools/blender/masks_build.py` | done | `assets/models/masks.glb` | 305 tris. Conscientious Objector; wear on the Head bone (see masks_build.py). |
| `mask_headline` | script `tools/blender/masks_build.py` | done | `assets/models/masks.glb` | 449 tris. The Headline; wear on the Head bone (see masks_build.py). |
| `vest_light` | script `tools/blender/vests_build.py` | done | `assets/models/vests.glb` | 296 tris. armor light_vest; wear on the Spine01 bone. |
| `vest_heavy` | script `tools/blender/vests_build.py` | done | `assets/models/vests.glb` | 408 tris. armor heavy_vest; wear on the Spine01 bone. |
| `char_player` | Meshy (pilot), imported by `tools/blender/meshy_build.py` | done (pilot, pending Kyle's review) | `assets/models/char_player.glb` | 8271 tris, own Meshy rig, clips: aim_shoot, carry_walk, crouch_idle, crouch_walk, hands_up, idle, interact, run, walk |
| `char_guard` | Meshy (pilot), imported by `tools/blender/meshy_build.py` | done (pilot, pending Kyle's review) | `assets/models/char_guard.glb` | 7242 tris, own Meshy rig, clips: aim_shoot, hands_up, idle, run, walk, ziptied |
| `standin_player` | script (stand-in) | placeholder | `assets/models/standin_player.glb` | shared stand-in rig, clips: idle, walk, run, crouch_idle, crouch_walk, carry_walk, aim_shoot, hands_up, ziptied, interact |
| `standin_guard` | script (stand-in) | placeholder | `assets/models/standin_guard.glb` | shared stand-in rig, clips: idle, walk, run, crouch_idle, crouch_walk, carry_walk, aim_shoot, hands_up, ziptied, interact |
| `standin_civilian` | script (stand-in) | placeholder | `assets/models/standin_civilian.glb` | shared stand-in rig, clips: idle, walk, run, crouch_idle, crouch_walk, carry_walk, aim_shoot, hands_up, ziptied, interact |
| `char_civilian` | script (stand-in) | placeholder | `assets/models/char_civilian.glb` | shared stand-in rig, clips: idle, walk, run, crouch_idle, crouch_walk, carry_walk, aim_shoot, hands_up, ziptied, interact |
| `floor_bank` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 10 tris. lobby floor: white marble slab, green diamonds where four slabs meet (tile name floor_bank). |
| `floor_vault` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 50 tris. vault floor: dark steel plate with seams, 1 m (tile name floor_vault). |
| `sign_bank` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 1540 tris. 'THIRD MOST TRUSTED BANK' fascia, 9 m wide, on the front wall's south face above the door (pivot = door cell centre, sign at 2.45-3.25 m). |
| `bank_lantern` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 78 tris. brass wall lantern on a short post, flanks the front door on the sidewalk (not solid). |
| `entry_mat` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 20 tris. green entrance mat with a brass edge, inside the front door (flat, walk over it). |
| `teller_window` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 176 tris. one teller window: 1 m of marble counter with a brass-framed glass screen; customers on the south side. Place in a row (decor rects, cover). |
| `teller_window_bell` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 636 tris. teller window with a brass bell and a little 'NEXT WINDOW' plaque (variety). |
| `teller_end` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 88 tris. counter end without glass (next to the staff gate). |
| `bank_bench` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 92 tris. lobby bench: dark wood slats on brass legs, faces south. |
| `check_desk` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 152 tris. standing island for deposit slips: marble top, brass pens on chains. |
| `stanchion` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 142 tris. brass queue post with a green velvet rope to the next post 1 m east (+X); a point, not solid. |
| `stanchion_end` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 70 tris. the last brass post of a queue line (no rope). |
| `queue_sign` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 726 tris. 'PLEASE WAIT HERE' sign on a brass stand (a point). |
| `rug_bank` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 32 tris. lobby rug: green velvet with a brass border (flat, walk over it). |
| `floor_seal` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 602 tris. brass bank seal set into the lobby floor, '3RD' (flat). |
| `atm` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 318 tris. ATM in a green marble surround, back against a wall, screen facing south. |
| `brass_lamp` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 70 tris. brass standing lamp with a warm shade (desks, lobby corners; a point). |
| `wall_clock` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 132 tris. brass wall clock on a short bracket, mounted high; back to a wall (a point). |
| `door_vault` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 470 tris. vault door for a 1-cell doorway in an east-west wall: round steel door, 2.1 m, in a frame on the wall's south face; child 'door_vault_leaf' hinges at x=-1.05 (rotate about Y to open, like the kit doors). Children: `door_vault_leaf`. |
| `vault_shelf` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 260 tris. steel vault shelving, 2 m, with banded cash boxes; back against a wall (decor, solid). |
| `loot_cash` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 628 tris. cash on a steel pallet cart (prop type loot_cash: a medium bag); child 'loot_cash_loot' is the cash (hidden once bagged). Children: `loot_cash_loot`. |
| `loot_gold` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 304 tris. gold bars stacked on a steel cart (prop type loot_gold: a heavy bag); child 'loot_gold_loot' is the gold. Children: `loot_gold_loot`. |
| `deposit_wall` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 406 tris. a 1 m bay of safe-deposit boxes, 2.2 m tall, back against a wall (decor, solid). |
| `loot_box` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 410 tris. a deposit-box bay with one marked box worth taking (prop type loot_box: light); child 'loot_box_loot' is that box's door and contents (hidden once bagged, leaving the empty slot). Children: `loot_box_loot`. |
| `server_rack` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 236 tris. server rack, 2 m, blinking LEDs, back against a wall (decor, solid). |
| `loot_drive` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 236 tris. server rack with the drive you came for (prop type loot_drive: light); child 'loot_drive_loot' is the glowing drive caddy. Children: `loot_drive_loot`. |
| `cash_trolley` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 124 tris. cash-in-transit trolley with grey sacks (loading bay decor, solid, cover). |
| `bank_partition` | script `tools/blender/bank_build.py` | done | `assets/models/bank.glb` | 34 tris. low marble half-wall with a brass rail, 1 m (loan-desk area divider; decor, solid, cover). |
| `char_civ_clerk` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_clerk.glb` | 3132 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_manager` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_manager.glb` | 3099 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_cust_elder` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_cust_elder.glb` | 3131 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_cust_young` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_cust_young.glb` | 3123 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_cust_coat` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_cust_coat.glb` | 3139 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_cust_suit` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_cust_suit.glb` | 3114 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_ped_teen` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_ped_teen.glb` | 3140 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_ped_courier` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_ped_courier.glb` | 3131 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_ped_oldman` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_ped_oldman.glb` | 3132 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `char_civ_ped_woman` | Meshy, imported by `tools/blender/civs_build.py` | done | `assets/models/char_civ_ped_woman.glb` | 3100 tris, own Meshy rig, clips: cower, hands_up, idle, run, walk, ziptied |
| `bldg_diner` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1596 tris. neighbour shop 'ROSA'S DINER', 9 x 20 cells, 6.8 m; not enterable. Children: `bldg_diner_sign`. |
| `bldg_laundromat` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1462 tris. neighbour shop 'KWIK WASH', 9 x 20 cells, 7.4 m; not enterable. Children: `bldg_laundromat_sign`. |
| `bldg_books` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1808 tris. neighbour shop 'PAGE TURNER', 7 x 20 cells, 6.6 m; not enterable. Children: `bldg_books_sign`. |
| `bldg_deli` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1554 tris. neighbour shop 'DELI', 7 x 20 cells, 7.2 m; not enterable. Children: `bldg_deli_sign`. |
| `bldg_tailor` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1166 tris. neighbour shop 'TAILOR', 7 x 20 cells, 6.2 m; not enterable. Children: `bldg_tailor_sign`. |
| `bldg_cinema` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1532 tris. across the street: one-storey cinema with a marquee; placed rotated 180. Children: `bldg_cinema_sign`. |
| `bldg_pharmacy` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1582 tris. across the street; placed rotated 180. Children: `bldg_pharmacy_sign`. |
| `bldg_bar` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1152 tris. across the street; placed rotated 180. Children: `bldg_bar_sign`. |
| `bldg_pawn` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1432 tris. across the street; placed rotated 180. Children: `bldg_pawn_sign`. |
| `bldg_cafe` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1650 tris. across the street; placed rotated 180. Children: `bldg_cafe_sign`. |
| `bldg_hardware` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 1434 tris. across the street; placed rotated 180. Children: `bldg_hardware_sign`. |
| `bldg_rear_a` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 484 tris. backdrop building, 18 x 12 cells, 9.0 m; rear face is -Y. |
| `bldg_rear_b` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 376 tris. backdrop building, 16 x 12 cells, 7.5 m; rear face is -Y. |
| `bldg_rear_c` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 390 tris. backdrop building, 21 x 12 cells, 6.0 m; rear face is -Y. |
| `bldg_rear_d` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 418 tris. backdrop building, 12 x 12 cells, 8.0 m; rear face is -Y. |
| `streetlight` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 78 tris. sodium streetlight, 4.8 m, arm reaches 1.6 m toward the road (-Y); the lamp (RJ_Sodium) is at (0, 4.55, +1.6) in glTF; the game adds a light pool under it. |
| `hydrant` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 122 tris. fire hydrant (mustard, never red), 0.75 m. |
| `mailbox` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 96 tris. street mailbox, slate blue, 1.15 m. |
| `newspaper_box` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 48 tris. newspaper vending box, teal, 1.0 m. |
| `trash_can` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 84 tris. street litter bin, 0.95 m. |
| `parking_meter` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 50 tris. parking meter, 1.3 m; screen is RJ_Screen. |
| `bench` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 104 tris. street bench, 1.8 m, seat faces -Y (the road). |
| `planter` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 58 tris. concrete planter with a shrub, 0.9 m square. |
| `planter_long` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 70 tris. long planter box with low hedge, 1.8 x 0.6 m. |
| `street_tree` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 74 tris. sidewalk tree in an iron grate pit; low-poly canopy at 2.6-4.4 m. |
| `dumpster` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 124 tris. alley dumpster, 1.9 x 1.0 m, sage with black lids; cover. Children: `dumpster_lid`. |
| `bin_bags` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 48 tris. pile of black bin bags, ~0.6 m. |
| `crates` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 34 tris. stack of wooden produce crates, 0.8 m. |
| `pallet` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 12 tris. wooden pallet leaning on a wall, back at +Y. |
| `bus_stop` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 102 tris. bus shelter, 3 x 2 cells: back glass panel at +Y, lit ad panel on the -X end, bench inside, roof at 2.4 m; front (open side) -Y toward the road. |
| `bus_sign` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 288 tris. bus stop pole with a teal BUS plate, 2.6 m. |
| `barricade` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 212 tris. road-work sawhorse barricade, 2 m, white/navy boards (not red, not amber); sodium blinker on top. Marks the ends of the playable street. |
| `manhole` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 28 tris. manhole cover, flush with the road. |
| `storm_drain` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 70 tris. curb storm drain grate; sits in the gutter on the road side of a curb (-Y edge). |
| `paint_centre` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 4 tris. double centre line along X through the pivot (pale yellow). |
| `paint_edge` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 2 tris. solid white edge line along X through the pivot. |
| `paint_dash` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 2 tris. white lane dash, 1 m along X (place every 2 m). |
| `paint_crosswalk` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 2 tris. one zebra bar of a crosswalk: 0.5 m (X) x 1 m (Y); place one per cell. |
| `paint_stop` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 2 tris. stop line across a lane: 0.3 m (X) x 1 m (Y) per cell. |
| `paint_tick` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 2 tris. parking bay tick: 0.1 m (X) x 0.6 m (Y), from the edge line toward the curb. |
| `car_sedan_plum` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 228 tris. parked sedan, Plum; long axis X, nose +X; cover. |
| `car_sedan_slate` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 228 tris. parked sedan, SlateBlue; long axis X, nose +X; cover. |
| `car_hatch_sage` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 228 tris. parked hatch, Sage; long axis X, nose +X; cover. |
| `car_hatch_cream` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 228 tris. parked hatch, Cream; long axis X, nose +X; cover. |
| `car_wagon_steel` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 228 tris. parked wagon, Steel; long axis X, nose +X; cover. |
| `car_wagon_navy` | script `tools/blender/street_build.py` | done | `assets/models/street.glb` | 228 tris. parked wagon, Navy; long axis X, nose +X; cover. |
<!-- RJ-TABLE:END -->
