// Combat (DESIGN.md "The alarm and the loud scramble" + "Weapons"): mouse aim, click to fire, R to reload,
// limited ammo, HP + regenerating armor, cuffed at 0 HP. Shooting buys space, not victory.
import { T } from '../tuning';
import { angleDiff } from './detection';
import { look, emptyInfo } from './detection';
import { civilianSpotted } from './civilian';
import { setState, startReport } from './guard';
import { cameraWentDark } from './cameras';
import { isDown, takeDown } from './takedown';
import { cower } from './security';
import type { Vec2 } from './level';
import type { Cop } from './police';
import type { Civilian, Guard, SecurityCamera } from './types';
import type { Sim } from './sim';

/** One gun's numbers (T.weapons, per loadout weapon). */
export interface WeaponStats {
  effect: 'lethal' | 'tranq' | 'stun';
  melee: boolean;
  mag: number;
  reserve: number;
  damage: number;
  pellets: number;
  fireInterval: number;
  reloadTime: number;
  range: number;
  spread: number; // degrees: per-shot jitter, or the whole cone for a shotgun
  noise: number;
  shieldPierce: number; // fraction of damage that gets through a shield's front (0 = blocked)
  stagger?: number; // seconds a shield unit hit this way can't fire
  sleep?: number; // tranq: seconds asleep
  arc?: number; // melee: degrees (total) the swing covers
}

export function weaponStats(sim: Sim): WeaponStats {
  return T.weapons[sim.loadout.weapon] as WeaponStats;
}

type Target = { kind: 'guard'; o: Guard } | { kind: 'civilian'; o: Civilian } | { kind: 'cop'; o: Cop } | { kind: 'camera'; o: SecurityCamera };

/** First thing a ray from `from` toward `dir` hits, up to `range` or the first wall. */
function trace(sim: Sim, from: Vec2, dir: Vec2, range: number): { t: number; hit: Target | null } {
  const wall = sim.grid.raycast(from.x, from.y, from.x + dir.x * range, from.y + dir.y * range);
  let best: Target | null = null;
  let bt = wall;
  const test = (pos: Vec2, r: number, tgt: Target) => {
    // ray-circle
    const ox = pos.x - from.x;
    const oy = pos.y - from.y;
    const along = ox * dir.x + oy * dir.y;
    if (along <= 0 || along > bt) return;
    const perp2 = ox * ox + oy * oy - along * along;
    if (perp2 > r * r) return;
    const t = along - Math.sqrt(r * r - perp2);
    if (t < bt) {
      bt = t;
      best = tgt;
    }
  };
  for (const g of sim.guards) if (!g.dead) test(g.pos, isDown(g) ? 0.35 : T.guard.radius + 0.1, { kind: 'guard', o: g });
  for (const c of sim.civilians) if (c.state !== 'dead') test(c.pos, T.civilian.radius + 0.1, { kind: 'civilian', o: c });
  for (const c of sim.cops) if (!c.down) test(c.pos, 0.4, { kind: 'cop', o: c });
  for (const c of sim.cameras) if (!c.dead) test(c.pos, 0.35, { kind: 'camera', o: c });
  return { t: bt, hit: best };
}

/**
 * Aim assist: snap to the live, visible target closest to `dir` within `arcDeg` (total), so a shot
 * in someone's general direction hits them even when the cursor trails a running target.
 * Falls back to `dir` itself.
 */
function assistedAim(sim: Sim, dir: number, arcDeg: number, W: WeaponStats): number {
  const p = sim.player;
  const arc = (arcDeg * Math.PI) / 360;
  let best = dir;
  let bestScore = Infinity;
  const consider = (pos: Vec2, priority: number) => {
    const d = Math.hypot(pos.x - p.pos.x, pos.y - p.pos.y);
    if (d > W.range || d < 0.2) return;
    const a = Math.atan2(pos.y - p.pos.y, pos.x - p.pos.x);
    const off = Math.abs(angleDiff(dir, a));
    if (off > arc || !sim.grid.canSee(p.pos, pos)) return;
    const score = off * 4 + d * 0.1 + priority;
    if (score < bestScore) {
      bestScore = score;
      best = a;
    }
  };
  // threats first, then guards, cameras, and civilians last (never preferred over a threat)
  for (const c of sim.cops) if (!c.down) consider(c.pos, 0);
  // civilians are never auto-targeted: hitting one has to be a real mistake
  for (const g of sim.guards) if (!isDown(g)) consider(g.pos, 0);
  if (W.effect === 'lethal') for (const c of sim.cameras) if (!c.dead) consider(c.pos, 1); // darts and batons do nothing to cameras
  return best;
}

export function updatePlayerWeapon(sim: Sim, fire: boolean, reload: boolean, dt: number, aimAt: Vec2 | null): void {
  const p = sim.player;
  const W = weaponStats(sim);
  p.fireCd = Math.max(0, p.fireCd - dt);
  if (p.reloadTimer > 0) {
    p.reloadTimer -= dt;
    if (p.reloadTimer <= 0) {
      const n = Math.min(W.mag - p.mag, p.reserve);
      p.mag += n;
      p.reserve -= n;
    }
  }
  // armor regenerates after a few seconds without being hit
  if (sim.time - p.lastHit > T.health.armorRegenDelay) p.armor = Math.min(p.armorMax, p.armor + T.health.armorRegenRate * dt);

  if (!p.masked || sim.interaction || p.frozen > 0) return;
  if (p.bagCount >= 2) {
    if (fire && p.fireCd <= 0) {
      sim.events.emit({ type: 'message', text: 'Both hands full. Throw a bag (F) to shoot.', tone: 'warn' });
      p.fireCd = 1;
    }
    return;
  }
  if (W.melee) {
    if (fire && p.fireCd <= 0) swing(sim, W, aimAt);
    return;
  }
  if (reload && p.reloadTimer <= 0 && p.mag < W.mag && p.reserve > 0) {
    p.reloadTimer = W.reloadTime;
    sim.events.emit({ type: 'message', text: 'Reloading...', tone: 'info' });
    return;
  }
  if (!fire || p.fireCd > 0 || p.reloadTimer > 0) return;
  if (p.mag <= 0) {
    if (p.reserve > 0) p.reloadTimer = W.reloadTime;
    else sim.events.emit({ type: 'message', text: 'Out of ammo.', tone: 'warn' });
    return;
  }
  p.mag--;
  p.fireCd = W.fireInterval;
  // aiming (right mouse): exactly at the cursor; hip fire: along the facing with assist
  const base = aimAt
    ? assistedAim(sim, Math.atan2(aimAt.y - p.pos.y, aimAt.x - p.pos.x), T.weapon.aimAssistArc, W)
    : assistedAim(sim, p.yaw, T.weapon.assistArc, W);
  p.yaw = base; // turn to the target you shot at
  const spreadRad = (W.spread * Math.PI) / 180;
  const move = (p.moving ? 2 : 1) * (aimAt ? 0.5 : 1);
  let anyHit = false;
  let mid: { x2: number; y2: number } | null = null;
  for (let i = 0; i < W.pellets; i++) {
    // a single bullet jitters; pellets fan across the whole cone (moving/aiming still widen/narrow it)
    const off = W.pellets > 1 ? spreadRad * move * ((i + sim.rng.next()) / W.pellets - 0.5) : spreadRad * move * (sim.rng.next() - 0.5);
    const a = base + off;
    const dir = { x: Math.cos(a), y: Math.sin(a) };
    const from = { x: p.pos.x + dir.x * 0.35, y: p.pos.y + dir.y * 0.35 };
    const { t, hit } = trace(sim, from, dir, W.range);
    sim.shots.push({ x1: from.x, y1: from.y, x2: from.x + dir.x * t, y2: from.y + dir.y * t, age: 0, by: 'player' });
    if (!mid || i === Math.floor(W.pellets / 2)) mid = { x2: from.x + dir.x * t, y2: from.y + dir.y * t };
    if (hit) {
      anyHit = true;
      hitWith(sim, hit, W, dir);
    }
  }
  // one shot event per trigger pull (audio plays one bang for a shotgun blast)
  const from = { x: p.pos.x + Math.cos(base) * 0.35, y: p.pos.y + Math.sin(base) * 0.35 };
  sim.events.emit({ type: 'shot', by: 'player', x1: from.x, y1: from.y, x2: mid!.x2, y2: mid!.y2, hit: anyHit });
  heardShot(sim, p.pos, W.noise);
}

/** Stun baton: hit the nearest target in reach inside the swing arc (toward the cursor while aiming). Silent. */
function swing(sim: Sim, W: WeaponStats, aimAt: Vec2 | null): void {
  const p = sim.player;
  p.fireCd = W.fireInterval;
  const dir = aimAt ? Math.atan2(aimAt.y - p.pos.y, aimAt.x - p.pos.x) : p.yaw;
  const half = ((W.arc ?? 90) * Math.PI) / 360;
  let best: Target | null = null;
  let bd = Infinity;
  const consider = (pos: Vec2, t: Target) => {
    const d = Math.hypot(pos.x - p.pos.x, pos.y - p.pos.y);
    if (d > W.range || d >= bd) return;
    if (Math.abs(angleDiff(dir, Math.atan2(pos.y - p.pos.y, pos.x - p.pos.x))) > half) return;
    if (!sim.grid.canSee(p.pos, pos)) return;
    bd = d;
    best = t;
  };
  for (const g of sim.guards) if (!isDown(g)) consider(g.pos, { kind: 'guard', o: g });
  for (const c of sim.cops) if (!c.down) consider(c.pos, { kind: 'cop', o: c });
  for (const c of sim.civilians) if (c.state !== 'dead' && c.state !== 'tied') consider(c.pos, { kind: 'civilian', o: c });
  const tgt = best as Target | null;
  const a = tgt ? Math.atan2(tgt.o.pos.y - p.pos.y, tgt.o.pos.x - p.pos.x) : dir;
  p.yaw = a;
  const reach = Math.min(W.range, bd);
  // a short streak so the swing reads (no 'shot' event: it isn't a gunshot)
  sim.shots.push({ x1: p.pos.x + Math.cos(a) * 0.3, y1: p.pos.y + Math.sin(a) * 0.3, x2: p.pos.x + Math.cos(a) * reach, y2: p.pos.y + Math.sin(a) * reach, age: 0, by: 'player' });
  if (tgt) hitWith(sim, tgt, W, { x: Math.cos(a), y: Math.sin(a) });
}

/** Apply one hit with the current weapon: damage, a tranq dart's sleep, or a baton's knockdown. */
function hitWith(sim: Sim, t: Target, W: WeaponStats, dir: Vec2): void {
  if (W.effect === 'lethal') return damage(sim, t, W.damage, dir, W);
  switch (t.kind) {
    case 'guard': {
      const g = t.o;
      if (isDown(g)) return;
      if (W.effect === 'tranq') {
        // asleep: no pager call; wakes after `sleep` s and calls it in, like any untied guard (zip-tie him to keep him down)
        setState(g, 'down');
        g.suspicion = 0;
        g.sees = false;
        g.pagerDone = true;
        g.pagerRinging = 0;
        g.downTime = T.takedown.downedWakeTime - (W.sleep ?? 60);
        sim.events.emit({ type: 'message', text: `${g.label} is asleep for ${W.sleep ?? 60} s. No pager.`, tone: 'info' });
      } else {
        takeDown(sim, g); // a baton drop is a takedown: the pager still rings
        sim.stats.takedowns++;
        sim.events.emit({ type: 'message', text: `${g.label} is down.`, tone: 'info' });
      }
      return;
    }
    case 'cop':
      t.o.down = true; // non-lethal: no kill on the receipt
      return;
    case 'civilian':
      cower(sim, t.o, Infinity); // out cold or terrified: either way they stay down
      return;
    case 'camera':
      return; // darts bounce off
  }
}

const seen = emptyInfo();

/**
 * A shot (Nov 21 rework): anyone who SEES you fire it confirms it (guards radio it in, civilians panic).
 * Anyone who only HEARS it comes to look: the guard climbs the ladder (investigate → search) instead of radioing.
 */
function heardShot(sim: Sim, at: Vec2, r: number): void {
  sim.emitNoise(at.x, at.y, r, 'shot'); // hearing guards investigate (guard.ts hearNoise)
  if (sim.alarm.tripped) return;
  const p = sim.player;
  for (const g of sim.guards) {
    if (isDown(g) || g.state === 'report' || g.state === 'alert') continue;
    if (!look(sim.grid, g, p, seen)) continue;
    g.lastKnown = { ...p.pos };
    startReport(sim, g, `${g.label} saw you fire a shot and called it in`);
  }
  for (const c of sim.civilians) {
    if (c.state !== 'wander' && c.state !== 'look') continue;
    const d = Math.hypot(c.pos.x - at.x, c.pos.y - at.y);
    if (look(sim.grid, c, p, seen)) {
      c.lastKnown = { ...at };
      c.suspicion = 100;
      civilianSpotted(sim, c);
    } else if (d <= r) {
      // heard something: turn and look
      c.lastKnown = { ...at };
      c.suspicion = Math.max(c.suspicion, T.detection.look + 5);
    }
  }
}

function damage(sim: Sim, t: Target, dmg: number, dir: Vec2, W: WeaponStats): void {
  switch (t.kind) {
    case 'guard': {
      const g = t.o;
      g.hp -= dmg;
      if (g.hp <= 0) {
        g.dead = true;
        g.pagerDone = true; // a shot guard doesn't get a pager call; his body still raises the alarm
        setState(g, 'down');
        sim.stats.kills++;
        sim.events.emit({ type: 'message', text: `${g.label} is down.`, tone: 'warn' });
      } else if (g.state !== 'alert' && g.state !== 'report' && !isDown(g)) {
        // shot and still standing: he calls it in
        g.lastKnown = { ...sim.player.pos };
        startReport(sim, g, `${g.label} was shot and called it in`);
      }
      break;
    }
    case 'civilian': {
      const c = t.o;
      c.state = 'dead';
      c.path = [];
      sim.stats.civilianCasualties++;
      sim.stats.kills++;
      sim.events.emit({ type: 'message', text: 'A civilian is down. Cleanup fee: $5,000.', tone: 'danger' });
      break;
    }
    case 'cop': {
      const c = t.o;
      // shields stop shots from the front (a shotgun's pellets get some through and stagger him)
      if (c.kind === 'shield' && Math.abs(angleDiff(c.yaw, Math.atan2(-dir.y, -dir.x))) < T.heat.shieldArc / 2) {
        sim.events.emit({ type: 'blocked', x: c.pos.x, y: c.pos.y });
        if (!W.shieldPierce) return;
        dmg *= W.shieldPierce;
        c.fireCd = Math.max(c.fireCd, W.stagger ?? 0);
      }
      c.hp -= dmg;
      if (c.hp <= 0) {
        c.down = true;
        sim.stats.kills++;
      }
      break;
    }
    case 'camera': {
      // shooting a camera trips nothing by itself: only someone watching the monitors (or walking past) notices
      cameraWentDark(sim, t.o, 'shot');
      break;
    }
  }
}

/** Cops and alerted guards shoot at the player when they can see them. */
export function updateEnemyFire(sim: Sim, dt: number): void {
  if (!sim.alarm.tripped || sim.ended) return;
  const p = sim.player;
  const shooters: { id: string; pos: Vec2; fireCd: number; set: (v: number) => void; dmg: number }[] = [];
  for (const g of sim.guards) if (g.state === 'alert' && !isDown(g)) shooters.push({ id: g.id, pos: g.pos, fireCd: g.fireCd, set: (v) => (g.fireCd = v), dmg: T.enemyFire.guardDamage });
  for (const c of sim.cops) if (!c.down) shooters.push({ id: c.id, pos: c.pos, fireCd: c.fireCd, set: (v) => (c.fireCd = v), dmg: c.kind === 'tactical' ? T.enemyFire.tacticalDamage : T.enemyFire.copDamage });
  const E = T.enemyFire;
  for (const s of shooters) {
    const cd = s.fireCd - dt;
    s.set(cd);
    if (cd > 0) continue;
    const d = Math.hypot(p.pos.x - s.pos.x, p.pos.y - s.pos.y);
    if (d > E.range || !sim.grid.canSee(s.pos, p.pos, p.crouch ? p.pos : undefined)) {
      s.set(0.3);
      continue;
    }
    s.set(sim.rng.range(E.intervalMin, E.intervalMax));
    let chance = E.hitBase - d * E.hitFalloff;
    if (p.sprinting && p.moving) chance -= E.sprintPenalty;
    chance = Math.max(E.hitMin, Math.min(E.hitBase, chance));
    const hit = sim.rng.chance(chance);
    const miss = hit ? 0 : sim.rng.range(-0.7, 0.7);
    sim.shots.push({ x1: s.pos.x, y1: s.pos.y, x2: p.pos.x + miss, y2: p.pos.y + miss, age: 0, by: s.id });
    sim.events.emit({ type: 'shot', by: s.id, x1: s.pos.x, y1: s.pos.y, x2: p.pos.x, y2: p.pos.y, hit });
    if (hit) hurtPlayer(sim, s.dmg);
  }
}

export function hurtPlayer(sim: Sim, dmg: number): void {
  const p = sim.player;
  p.lastHit = sim.time;
  const absorbed = Math.min(p.armor, dmg);
  p.armor -= absorbed;
  p.hp -= dmg - absorbed;
  sim.events.emit({ type: 'playerHit', hp: p.hp });
  if (p.hp <= 0) {
    p.hp = 0;
    sim.endJob('cuffed', 'Shot down and cuffed');
  }
}

export function updateShots(sim: Sim, dt: number): void {
  for (const s of sim.shots) s.age += dt;
  sim.shots = sim.shots.filter((s) => s.age < 0.15);
}
