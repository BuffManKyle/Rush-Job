#!/usr/bin/env python3
"""Third Most Trusted Bank, ground floor: writes levels/bank.tmj from the tables below (owner: rj-street).

    py tools/level/bank_map.py

The whole map is generated, so edit this file rather than the .tmj (Tiled is still fine for looking).
Same format as levels/glint.tmj: tile layers `floor` and `walls`, object layers for doors, props,
zones, spawns, routes, cameras, shuffle, civilians, security, and the `decor` layer that
src/view/street.ts dresses the level from (rect = solid, point = walk over it, polyline = repeated).

Layout (1 cell = 1 m; x east, y south). The bank is x 16-60, y 2-24, the street runs below it, an
alley on the east side leads to Dot's van.

    y 3-6   break room | VAULT (code or C4) | deposit boxes (locked) | server room | loading bay -> back door
    y 7     ----------- doors -----------------------------------------------------------------
    y 8-9   back hallway (restricted)
    y 10    ----------- doors -----------------------------------------------------------------
    y 11-12 teller line (behind the counter)          | security room | manager's office
    y 13    teller windows (counter) + staff gate     |               |   (glass to the lobby)
    y 14-23 LOBBY (public)                                             | loan desks
    y 24    front: shop windows, front door (33, 24)
    y 25-38 sidewalk, road, sidewalk; neighbours west and east, across the street, and behind
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
TMJ = os.path.join(ROOT, "levels", "bank.tmj")
TILES = os.path.join(ROOT, "levels", "tiles.png")
W, H, PX = 76, 44, 32

# tileset (shared tiles.png; ids 7-9 are the bank's)
TILESET = [("floor", "floor_showroom"), ("floor", "floor_back"), ("floor", "floor_sidewalk"), ("floor", "floor_asphalt"),
           ("wall", "wall"), ("window", "window"), ("floor", "floor_concrete"), ("floor", "floor_bank"),
           ("floor", "floor_vault"), ("floor", "floor_carpet"), ("floor", "floor_marble")]
GID = {name: i + 1 for i, (_, name) in enumerate(TILESET)}
TILE_RGB = {"floor_bank": (47, 102, 82), "floor_vault": (58, 63, 71), "floor_carpet": (59, 53, 80), "floor_marble": (242, 239, 232)}

# street rows
SIDE_N = range(25, 28)      # curb on row 27's south edge
ROAD = range(28, 36)        # parking 28-29, lanes 30-31 | 32-33, parking 34-35
SIDE_S = range(36, 39)
CROSS_X = (30, 34)          # crosswalk in front of the bank door
ALLEY_X = range(61, 67)
ALLEY_Y = range(3, 25)

floor = [""] * (W * H)
walls = [""] * (W * H)


def fill(name, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            floor[y * W + x] = name


def wall(x0, y0, x1, y1, kind="wall"):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            walls[y * W + x] = kind


# ---- floors ----
fill("floor_bank", 17, 14, 50, 23)          # lobby
fill("floor_bank", 51, 20, 59, 23)          # loan desks
fill("floor_back", 17, 11, 41, 12)          # teller line
fill("floor_back", 43, 11, 50, 13)          # security room
fill("floor_carpet", 52, 11, 59, 18)        # manager's office
fill("floor_back", 17, 8, 59, 9)            # back hallway
fill("floor_back", 17, 3, 22, 6)            # break room
fill("floor_vault", 24, 3, 35, 6)           # vault
fill("floor_marble", 37, 3, 46, 6)          # deposit boxes
fill("floor_back", 48, 3, 53, 6)            # server room
fill("floor_back", 55, 3, 59, 6)            # loading bay
fill("floor_concrete", ALLEY_X[0], ALLEY_Y[0], ALLEY_X[-1], ALLEY_Y[-1])
for y in SIDE_N:
    fill("floor_sidewalk", 0, y, W - 1, y)
for y in ROAD:
    fill("floor_asphalt", 0, y, W - 1, y)
for y in SIDE_S:
    fill("floor_sidewalk", 0, y, W - 1, y)

# ---- walls ----
wall(16, 2, 60, 2); wall(16, 24, 60, 24); wall(16, 2, 16, 24); wall(60, 2, 60, 24)     # shell
wall(17, 7, 59, 7)                                                                      # north rooms / hallway
for x in (23, 36, 47, 54):
    wall(x, 3, x, 6)
wall(17, 10, 59, 10)                                                                    # hallway / front rooms
wall(42, 10, 42, 14); wall(42, 14, 50, 14); wall(51, 10, 51, 19); wall(51, 19, 59, 19)  # security, manager
wall(17, 13, 18, 13); wall(40, 13, 40, 13)                                              # counter ends, gate posts
for x in range(18, 31):                                                                 # front windows
    if x not in (22, 26):
        wall(x, 24, x, 24, "window")
for x in range(36, 49):
    if x not in (40, 44):
        wall(x, 24, x, 24, "window")
for x in range(52, 59):
    if x != 55:
        wall(x, 24, x, 24, "window")
for y in range(12, 16):                                                                 # manager's glass
    wall(51, y, 51, y, "window")
for x in (53, 54, 56, 57):
    wall(x, 19, x, 19, "window")

# ---- doors (wall cleared under each; floor follows the room it opens from) ----
DOORS = [  # name, x, y, props
    ("front_door", 33, 24, {"open": True}),
    ("break_door", 20, 7, {}),
    ("vault_door", 29, 7, {"locked": True, "vault": True}),
    ("deposit_door", 41, 7, {"locked": True}),
    ("server_door", 50, 7, {"lockChance": 0.5}),
    ("loading_door", 57, 7, {}),
    ("teller_back_door", 21, 10, {}),
    ("security_door", 46, 10, {"lockChance": 0.5}),
    ("mgr_back_door", 56, 10, {}),
    ("teller_gate", 41, 13, {}),
    ("mgr_door", 51, 17, {}),
    ("back_door", 60, 5, {"lockChance": 0.5}),
]
for name, x, y, _ in DOORS:
    walls[y * W + x] = ""
    floor[y * W + x] = "floor_vault" if name == "vault_door" else "floor_bank" if name in ("front_door", "teller_gate", "mgr_door") else "floor_back"

# ---- gameplay props (sim types) ----
PROPS = [  # name, type, x, y, w, h, props
    ("mgr_desk", "desk", 54, 14, 3, 1, {"cover": True}),
    ("loan_desk_1", "desk", 52, 21, 3, 1, {"cover": True}),
    ("loan_desk_2", "desk", 56, 21, 3, 1, {"cover": True}),
    ("break_table", "desk", 18, 4, 3, 1, {"cover": True}),
    ("security_desk", "security_desk", 44, 11, 2, 1, {"cover": True}),
    ("van", "van", 62, 3, 4, 4, {}),
    # the score: vault (cash medium, gold heavy), deposit boxes (light), the server drive (light)
    ("cash_1", "loot_cash", 25, 3, 1, 1, {"value": 30000}),
    ("cash_2", "loot_cash", 27, 3, 1, 1, {"value": 30000}),
    ("cash_3", "loot_cash", 32, 3, 1, 1, {"value": 30000}),
    ("cash_4", "loot_cash", 34, 3, 1, 1, {"value": 30000}),
    ("gold_1", "loot_gold", 25, 5, 1, 1, {"value": 45000}),
    ("gold_2", "loot_gold", 34, 5, 1, 1, {"value": 45000}),
    ("box_1", "loot_box", 38, 3, 1, 1, {"value": 6000}),
    ("box_2", "loot_box", 40, 3, 1, 1, {"value": 9000}),
    ("box_3", "loot_box", 42, 3, 1, 1, {"value": 5000}),
    ("box_4", "loot_box", 44, 3, 1, 1, {"value": 8000}),
    ("box_manager", "loot_box", 45, 3, 1, 1, {"value": 20000}),
    ("server_drive", "loot_drive", 50, 3, 1, 1, {"value": 15000}),
]

ZONES = [  # name, type, x, y, w, h
    ("back_of_house", "restricted", 17, 3, 43, 7),
    ("behind_counter", "restricted", 17, 11, 25, 2),
    ("security_room", "restricted", 43, 11, 8, 3),
    ("manager_office", "restricted", 52, 11, 8, 8),
    ("van_drop", "van_drop", 62, 7, 4, 2),
    ("lobby", "lobby", 24, 17, 18, 5),
    ("property_bounds", "property", 16, 2, 51, 23),
    ("wander_lobby", "wander", 19, 17, 30, 5.5),
    ("wander_queue", "wander", 23, 14.3, 14, 1.2),
    ("wander_teller", "wander", 18.5, 11.2, 21, 1.4),
    ("wander_mgr", "wander", 52.5, 11.4, 6, 1.8),
    ("wander_loans", "wander", 52.5, 20.15, 6, 0.5),
    ("wander_break", "wander", 17.5, 5.3, 5, 1.2),
    ("wander_sidewalk_n", "wander", 1, 25, 74, 3),
    ("wander_sidewalk_s", "wander", 1, 36, 74, 3),
]

SPAWNS = [("player_start", "player_start", 33.5, 26.5, {}), ("lobby_spawn", "lobby_spawn", 33.5, 20.5, {}),
          ("police_front_1", "police_spawn", 2.5, 30.5, {"entrance": "front"}),
          ("police_front_2", "police_spawn", 73.5, 33.5, {"entrance": "front"}),
          ("police_alley", "police_spawn", 63.5, 26.5, {"entrance": "alley"})]

ROUTES = [  # name, guard, wait, points
    ("A1_lobby_loop", "A", 1.5, [(19.5, 15.5), (40.5, 15.5), (49.5, 17.5), (49.5, 22.5), (19.5, 22.5)]),
    ("A2_door_post", "A", 2.5, [(33.5, 21.5), (25.5, 18.0), (41.5, 18.0), (46.5, 21.5), (57.5, 22.5), (33.5, 21.5)]),
    ("B1_hall", "B", 2.0, [(18.5, 8.5), (58.5, 8.5), (57.5, 4.5), (58.5, 8.5)]),
    ("B2_rooms", "B", 2.0, [(18.5, 8.5), (20.5, 5.5), (20.5, 8.5), (41.5, 8.5), (41.5, 5.0), (41.5, 8.5), (58.5, 8.5)]),
    ("C1_tellers", "C", 2.0, [(18.5, 11.5), (40.5, 11.5), (21.5, 9.0), (55.5, 9.0), (55.5, 12.0)]),
    ("C2_manager", "C", 2.5, [(40.5, 11.5), (21.5, 11.5), (21.5, 9.0), (56.5, 9.0), (57.5, 12.5), (53.5, 16.5), (49.5, 16.5)]),
]

CAMERAS = [  # name, x, y, yaw, sweep, period
    ("cam_lobby_w", 17.3, 14.3, 45, 80, 8),
    ("cam_lobby_e", 50.6, 15.3, 140, 80, 8),
    ("cam_teller", 41.6, 11.3, 180, 60, 7),
    ("cam_hall_w", 17.3, 8.2, 0, 50, 9),
    ("cam_hall_e", 59.6, 9.6, 190, 60, 9),
    ("cam_vault", 24.3, 3.3, 30, 70, 8),
    ("cam_alley", 60.6, 23.4, 290, 70, 9),
]

CODE_NOTES = [("note_mgr_desk", 55.2, 14.5), ("note_loan_desk", 53.0, 21.5), ("note_break", 19.0, 4.5)]

CIVILIANS = [  # name, x, y, role, wander, pedestrian
    ("clerk", 24.5, 12.0, "staff", "wander_teller", False),
    ("teller_2", 30.5, 12.0, "staff", "wander_teller", False),
    ("teller_3", 36.5, 12.0, "staff", "wander_teller", False),
    ("manager", 55.5, 12.4, "staff", "wander_mgr", False),
    ("loan_officer", 54.5, 20.4, "staff", "wander_loans", False),
    ("customer_1", 26.5, 14.8, "customer", "wander_queue", False),
    ("customer_2", 30.5, 14.8, "customer", "wander_queue", False),
    ("customer_3", 22.5, 19.5, "customer", "wander_lobby", False),
    ("customer_4", 38.5, 20.5, "customer", "wander_lobby", False),
    ("customer_5", 45.5, 18.5, "customer", "wander_lobby", False),
    ("customer_6", 54.0, 22.6, "customer", "wander_loans", False),
    ("ped_1", 8.5, 26.5, "customer", "wander_sidewalk_n", True),
    ("ped_2", 68.5, 26.5, "customer", "wander_sidewalk_n", True),
    ("ped_3", 20.5, 37.5, "customer", "wander_sidewalk_s", True),
    ("ped_4", 58.5, 37.5, "customer", "wander_sidewalk_s", True),
]

SECURITY = [  # name, type, x, y, props
    ("panic_teller", "panic_button", 31.5, 12.6, {}),
    ("panic_mgr", "panic_button", 55.0, 13.6, {}),
    ("breaker", "breaker", 48.4, 5.5, {}),
    ("operator_seat", "operator_seat", 45.0, 12.6, {}),
    ("break_spot", "break_spot", 20.5, 5.7, {}),
    ("junction_box", "junction_box", 53.7, 4.5, {"group": "cam_hall_w,cam_hall_e,cam_vault"}),
]


# ---- decor -------------------------------------------------------------------------------
def solid(piece, x, y, w=1, h=1, rot=0, **kw):
    return dict(piece=piece, x=x, y=y, w=w, h=h, rot=rot, **kw)


def point(piece, x, y, rot=0, **kw):
    return dict(piece=piece, x=x, y=y, rot=rot, point=True, **kw)


def line(piece, pts, step, rot=0):
    return dict(piece=piece, pts=pts, step=step, rot=rot)


def pole(piece, x, y, rot=0):
    return solid(piece, x + 0.3, y + 0.3, 0.4, 0.4, rot)


DECOR = []
# neighbours: west and east of the bank (fronts south), across the street (rot 180), behind
DECOR += [solid("bldg_laundromat", 0, 5, 9, 20), solid("bldg_books", 9, 5, 7, 20),
          solid("bldg_diner", 67, 5, 9, 20)]
for name, x, w in (("bldg_hardware", 0, 12), ("bldg_cafe", 12, 12), ("bldg_cinema", 24, 16), ("bldg_pawn", 40, 10),
                   ("bldg_pharmacy", 50, 12), ("bldg_bar", 62, 10), ("bldg_deli", 72, 7)):
    DECOR.append(solid(name, x, 39, w, 12, 180))
for name, x, w in (("bldg_rear_b", 0, 16), ("bldg_rear_a", 16, 18), ("bldg_rear_c", 34, 21), ("bldg_rear_a", 55, 18)):
    DECOR.append(solid(name, x, -10, w, 12))
DECOR += [solid("bldg_rear_d", -12, 13, 12, 12), solid("bldg_rear_d", 76, 13, 12, 12),
          solid("bldg_rear_c", -21, 39, 21, 12, 180), solid("bldg_rear_b", 79, 39, 16, 12, 180),
          solid("bldg_rear_a", -18, 1, 18, 12), solid("bldg_rear_b", 76, 1, 16, 12)]
for y in range(25, 39, 2):                                    # street ends: road works
    DECOR += [solid("barricade", 0, y, 1, 2, 90), solid("barricade", 75, y, 1, 2, -90)]

# north sidewalk (curb row 27)
for x in (6, 22, 44, 58, 70):
    DECOR.append(pole("streetlight", x, 27))
for x in (3, 10, 15, 26, 40, 50, 64, 73):
    DECOR.append(pole("parking_meter", x, 27))
DECOR += [pole("hydrant", 13, 27), pole("hydrant", 61, 27), pole("trash_can", 28, 27), pole("trash_can", 47, 27),
          pole("newspaper_box", 37, 27), pole("mailbox", 19, 27),
          solid("bench", 4, 25, 2, 1), solid("planter_long", 11, 25, 2, 1), solid("planter", 29, 25), solid("planter", 37, 25),
          solid("planter_long", 45, 25, 2, 1), solid("planter_long", 53, 25, 2, 1), solid("planter", 69, 25)]
DECOR += [point("bank_lantern", 31.5, 25.35), point("bank_lantern", 35.5, 25.35)]
# south sidewalk (curb row 36): face the road = rot 180
for x in (14, 30, 46, 62):
    DECOR.append(pole("streetlight", x, 36, 180))
for x in (5, 20, 52, 70):
    DECOR.append(pole("parking_meter", x, 36, 180))
for x in (9, 38, 66):
    DECOR.append(solid("street_tree", x, 36))
DECOR += [pole("trash_can", 24, 36, 180), pole("trash_can", 56, 36, 180), pole("mailbox", 42, 36, 180),
          pole("hydrant", 27, 36, 180), pole("newspaper_box", 58, 36, 180), pole("bus_sign", 17, 36, 180),
          solid("bus_stop", 18, 37, 3, 2, 180), solid("bench", 34, 38, 2, 1, 180), solid("planter", 48, 38)]
# alley: van at the top, bins along the walls (back door at (60, 5): keep x61 y4-6 clear)
DECOR += [solid("dumpster", 66, 12, 1, 2, -90, cover=True), solid("dumpster", 61, 16, 1, 2, 90, cover=True),
          point("bin_bags", 66.5, 14.5), point("bin_bags", 61.5, 18.5, 40), point("pallet", 66.6, 19.5, -90),
          point("bin_bags", 66.4, 21.2, 110), solid("crates", 66, 9), point("manhole", 63.5, 15.0)]
# parked cars (cover): north lane faces west, south lane faces east
for piece, x in (("car_sedan_plum", 2), ("car_hatch_sage", 8), ("car_wagon_navy", 15), ("car_sedan_slate", 22),
                 ("car_hatch_cream", 41), ("car_wagon_steel", 48), ("car_sedan_plum", 70)):
    DECOR.append(solid(piece, x, 28, 4, 2, 180, cover=True))
for piece, x in (("car_wagon_steel", 3), ("car_sedan_slate", 11), ("car_hatch_cream", 22), ("car_sedan_plum", 39),
                 ("car_hatch_sage", 52), ("car_wagon_navy", 63), ("car_sedan_slate", 69)):
    DECOR.append(solid(piece, x, 34, 4, 2, 0, cover=True))
# road paint
DECOR += [line("paint_centre", [(1, 32.0), (CROSS_X[0] - 1, 32.0)], 1), line("paint_centre", [(CROSS_X[1] + 1, 32.0), (75, 32.0)], 1)]
for y in (30.0, 34.0):
    DECOR += [line("paint_edge", [(1, y), (CROSS_X[0] - 1, y)], 1), line("paint_edge", [(CROSS_X[1] + 1, y), (75, y)], 1)]
DECOR += [line("paint_tick", [(1, 29.7), (CROSS_X[0] - 1, 29.7)], 6), line("paint_tick", [(CROSS_X[1] + 1, 29.7), (75, 29.7)], 6),
          line("paint_tick", [(1, 34.3), (CROSS_X[0] - 1, 34.3)], 6), line("paint_tick", [(CROSS_X[1] + 1, 34.3), (75, 34.3)], 6)]
for x in range(*CROSS_X):
    DECOR.append(line("paint_crosswalk", [(x + 0.5, 28), (x + 0.5, 36)], 1, 90))
DECOR += [line("paint_stop", [(CROSS_X[1] + 0.6, 30), (CROSS_X[1] + 0.6, 32)], 1),
          line("paint_stop", [(CROSS_X[0] - 0.6, 32), (CROSS_X[0] - 0.6, 34)], 1),
          point("manhole", 18.5, 31.0), point("manhole", 55.5, 33.0),
          point("storm_drain", 12.5, 28.0), point("storm_drain", 50.5, 28.0), point("storm_drain", 26.5, 36.0, 180)]

# ---- inside the bank ----
# teller line: windows x 19-39 on row 13 (solid, cover); a little variety
for x in range(19, 40):
    piece = "teller_end" if x in (19, 39) else "teller_window_bell" if x % 4 == 1 else "teller_window"
    DECOR.append(solid(piece, x, 13, cover=True))
DECOR += [point("entry_mat", 33.5, 22.9), point("floor_seal", 33.5, 19.2), point("rug_bank", 19.0, 18.5, 90),
          point("rug_bank", 48.0, 18.5, 90)]
for x in range(24, 32):                                        # the queue: stanchions on row 16
    DECOR.append(point("stanchion", x + 0.5, 16.2))
DECOR += [point("stanchion_end", 32.5, 16.2), point("queue_sign", 23.6, 16.2)]
DECOR += [solid("bank_bench", 17, 16, 1, 2, 90), solid("bank_bench", 17, 20, 1, 2, 90),
          solid("bank_bench", 49, 16, 1, 2, -90), solid("bank_bench", 49, 20, 1, 2, -90),
          solid("check_desk", 25, 20, 2, 1, cover=True), solid("check_desk", 40, 20, 2, 1, cover=True),
          solid("atm", 17, 14, 1, 1, 90), solid("plant", 17, 23), solid("plant", 50, 23), solid("plant", 41, 14),
          solid("plant", 50, 15), point("brass_lamp", 17.5, 18.6), point("brass_lamp", 49.5, 18.6),
          point("wall_clock", 46.5, 14.8), point("wall_clock", 20.5, 13.4)]
# loan desks (desks themselves are gameplay props): customer chairs, a partition, a lamp
DECOR += [point("office_chair", 53.0, 22.6, 180), point("office_chair", 57.0, 22.6, 180),
          solid("bank_partition", 55, 20, cover=True), point("brass_lamp", 59.5, 20.5), solid("plant", 59, 23)]
# teller line, behind the counter
DECOR += [solid("filing_cabinet", 17, 11), solid("water_cooler", 40, 11), point("trash_bin", 25.5, 11.3),
          point("trash_bin", 33.5, 11.3)]
# security room
DECOR += [solid("filing_cabinet", 50, 11), solid("filing_cabinet", 49, 11)]
# manager's office
DECOR += [solid("bookshelf", 59, 12, 1, 1, -90), solid("bookshelf", 59, 13, 1, 1, -90), solid("filing_cabinet", 52, 11),
          solid("plant", 59, 18), solid("plant", 52, 18), point("rug_bank", 55.5, 16.5), point("brass_lamp", 58.6, 15.5),
          point("office_chair", 54.5, 15.6, 180), point("office_chair", 56.5, 15.6, 180)]
# back hallway and back rooms
DECOR += [
          solid("water_cooler", 17, 3), solid("plant", 22, 3), point("trash_bin", 22.5, 6.3),
          solid("vault_shelf", 24, 3), solid("vault_shelf", 35, 3), solid("vault_shelf", 30, 3), solid("vault_shelf", 24, 6, 1, 1, 90),
          solid("vault_shelf", 35, 6, 1, 1, -90),
          solid("deposit_wall", 37, 3), solid("deposit_wall", 39, 3), solid("deposit_wall", 41, 3),
          solid("deposit_wall", 43, 3), solid("deposit_wall", 46, 3),
          solid("deposit_wall", 46, 5, 1, 1, -90),
          solid("server_rack", 48, 3), solid("server_rack", 49, 3), solid("server_rack", 51, 3), solid("server_rack", 52, 3),
          solid("cash_trolley", 55, 3, cover=True), solid("cash_trolley", 56, 3, cover=True), solid("crates", 59, 3)]


# ---------------------------------------------------------------------------------------
def tile_png():
    from PIL import Image
    im = Image.open(TILES)
    n = len(TILESET)
    if im.width >= n * PX:
        return
    out = Image.new(im.mode, (n * PX, PX))
    out.paste(im, (0, 0))
    for i, (_, name) in enumerate(TILESET):
        if i * PX >= im.width:
            rgb = TILE_RGB.get(name, (128, 128, 128))
            out.paste(Image.new(im.mode, (PX, PX), rgb if im.mode == "RGB" else rgb + (255,)), (i * PX, 0))
    out.save(TILES)


def main():
    nid = [1]

    def obj(name, typ, x, y, w=0.0, h=0.0, props=None, **extra):
        o = {"id": nid[0], "name": name, "type": typ, "x": round(x * PX, 2), "y": round(y * PX, 2),
             "width": round(w * PX, 2), "height": round(h * PX, 2), "rotation": 0, "visible": True,
             "properties": [prop(k, v) for k, v in (props or {}).items()]}
        o.update(extra)
        nid[0] += 1
        return o

    def prop(name, value):
        t = "bool" if isinstance(value, bool) else "float" if isinstance(value, float) else "int" if isinstance(value, int) else "string"
        return {"name": name, "type": t, "value": value}

    layers = []

    def tile_layer(name, data):
        layers.append({"id": len(layers) + 1, "name": name, "type": "tilelayer", "width": W, "height": H, "x": 0, "y": 0,
                       "opacity": 1, "visible": True, "data": [GID[v] if v else 0 for v in data]})

    def obj_layer(name, objects):
        layers.append({"id": len(layers) + 1, "name": name, "type": "objectgroup", "draworder": "topdown", "x": 0, "y": 0,
                       "opacity": 1, "visible": True, "objects": objects})

    tile_layer("floor", floor)
    tile_layer("walls", walls)

    dec = []
    counts = {}
    for e in DECOR:
        counts[e["piece"]] = counts.get(e["piece"], 0) + 1
        name = f"{e['piece']}_{counts[e['piece']]}"
        props = {"piece": e["piece"], "rot": float(e["rot"])}
        if "pts" in e:
            x0, y0 = e["pts"][0]
            props["step"] = float(e["step"])
            dec.append(obj(name, "decor", x0, y0, polyline=[{"x": (px - x0) * PX, "y": (py - y0) * PX} for px, py in e["pts"]], props=props))
        elif e.get("point"):
            dec.append(obj(name, "decor", e["x"], e["y"], point=True, props=props))
        else:
            if e.get("cover"):
                props["cover"] = True
            if e["piece"].startswith("bldg_"):
                props["opaque"] = True
            dec.append(obj(name, "decor", e["x"], e["y"], e["w"], e["h"], props=props))
    obj_layer("decor", dec)
    obj_layer("doors", [obj(n, "door", x, y, 1, 1, props=p) for n, x, y, p in DOORS])
    pr = []
    for n, t, x, y, w, h, p in PROPS:
        pr.append(obj(n, t, x, y, w, h, props=p))
    obj_layer("props", pr)
    obj_layer("zones", [obj(n, t, x, y, w, h) for n, t, x, y, w, h in ZONES])
    obj_layer("spawns", [obj(n, t, x, y, point=True, props=p) for n, t, x, y, p in SPAWNS])
    ro = []
    for n, g, wait, pts in ROUTES:
        x0, y0 = pts[0]
        ro.append(obj(n, "route", x0, y0, props={"guard": g, "wait": float(wait)},
                      polyline=[{"x": (px - x0) * PX, "y": (py - y0) * PX} for px, py in pts]))
    obj_layer("routes", ro)
    obj_layer("cameras", [obj(n, "camera", x, y, point=True, props={"yaw": yaw, "sweep": sw, "period": per})
                          for n, x, y, yaw, sw, per in CAMERAS])
    obj_layer("shuffle", [obj(n, "code_note", x, y, point=True, props={"group": "safe_code"}) for n, x, y in CODE_NOTES])
    civ = []
    for n, x, y, role, zone, ped in CIVILIANS:
        p = {"role": role, "wander": zone}
        if ped:
            p["pedestrian"] = True
        civ.append(obj(n, "civilian", x, y, point=True, props=p))
    obj_layer("civilians", civ)
    obj_layer("security", [obj(n, t, x, y, point=True, props=p) for n, t, x, y, p in SECURITY])

    tiles = [{"id": i, "properties": [{"name": "kind", "type": "string", "value": k},
                                      {"name": "name", "type": "string", "value": n}]} for i, (k, n) in enumerate(TILESET)]
    d = {"compressionlevel": -1, "width": W, "height": H, "infinite": False, "orientation": "orthogonal",
         "renderorder": "right-down", "tiledversion": "1.10.2", "version": "1.10", "type": "map",
         "tilewidth": PX, "tileheight": PX, "nextlayerid": len(layers) + 1, "nextobjectid": nid[0],
         "properties": [{"name": "title", "type": "string", "value": "Third Most Trusted Bank"}],
         "tilesets": [{"firstgid": 1, "name": "rj_tiles", "image": "tiles.png", "imagewidth": len(TILESET) * PX,
                       "imageheight": PX, "columns": len(TILESET), "tilecount": len(TILESET), "tilewidth": PX,
                       "tileheight": PX, "margin": 0, "spacing": 0, "tiles": tiles}],
         "layers": layers}
    tile_png()
    with open(TMJ, "w", encoding="utf-8", newline="\n") as f:
        json.dump(d, f, indent=1)
        f.write("\n")
    print(f"bank.tmj: {W} x {H}, {len(dec)} decor, {len(PROPS)} props, {len(CIVILIANS)} civilians, {len(CAMERAS)} cameras")


if __name__ == "__main__":
    main()
