// Pre-job loadout screen ("the locker"): your character in front of a wall, turned three-quarters to the
// camera so the mask reads, holding the chosen weapon and wearing the chosen vest. The kit itself sits in one
// column of cards on the right, each with a rendered picture of its item; click a card to pick from tiles.
// Gadgets aren't worn: their cards (keys 1 and 2) are where they live. Cash shows top right.
// Everything is unlocked while testing (UNLOCK_ALL); the shop comes later. The wall is a stand-in until the
// menu scene is designed. The job name (rj-street, src/data/jobs.ts) cycles with a click or Tab.
import * as THREE from 'three';
import { ARMORS, GADGETS, MASKS, UNLOCK_ALL, WEAPONS, cleanLoadout, type GadgetId, type Loadout } from '../data/loadout';
import { loadProgress } from '../wallet';
import { ThumbRenderer, type ThumbView } from './itemThumbs';
import { play, type CharInstance, type Kit } from './kit';
import { dress, undress, type Outfit } from './outfit';

const KEY = 'rj.loadout';

export function savedLoadout(): Loadout {
  try {
    const raw = localStorage.getItem(KEY);
    return cleanLoadout(raw ? JSON.parse(raw) : null);
  } catch {
    return cleanLoadout(null);
  }
}

function save(l: Loadout): void {
  try {
    localStorage.setItem(KEY, JSON.stringify(l));
  } catch {
    /* private window: fine, it just won't be remembered */
  }
}

type SlotId = 'mask' | 'weapon' | 'armor' | 'gadget0' | 'gadget1';

interface Option {
  id: string;
  name: string;
  tag: string; // price / unlock line
  line: string; // stats or what it answers
  blurb: string;
  thumb: string; // data URL ('' = none)
  disabled?: string;
  note?: string; // e.g. "in slot 2: swaps"
}

const money = (n: number) => `$${n.toLocaleString()}`;
const MASK_PIECE: Record<Loadout['mask'], string> = { plain: 'mask_regular', rumor: 'mask_rumor', suit: 'mask_suit', objector: 'mask_objector', headline: 'mask_headline' };
const VEST_PIECE: Record<Loadout['armor'], string | null> = { suit: null, light_vest: 'vest_light', heavy_vest: 'vest_heavy' };

/** Show the locker; resolves with the chosen loadout when the player starts the job. */
export function pickLoadout(title: string, kit: Kit | null, nextJob?: () => string): Promise<Loadout> {
  return new Promise((resolve) => {
    let cur = savedLoadout();
    const progress = loadProgress();
    const root = document.createElement('div');
    root.className = 'locker';
    document.body.appendChild(root);

    // ---------- 3D: wall, floor, character ----------
    const renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setPixelRatio(Math.min(2, window.devicePixelRatio));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.ACESFilmicToneMapping;
    root.appendChild(renderer.domElement);
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(0x0d1424);
    scene.fog = new THREE.Fog(0x0d1424, 6, 12);
    const cam = new THREE.PerspectiveCamera(30, 1, 0.1, 50);

    for (let x = -7; x <= 7; x++) {
      const w = kit?.clone('wall_full_ext');
      if (w) {
        w.position.set(x, 0, -1.6);
        scene.add(w);
      }
      for (let z = -1; z <= 4; z++) {
        const f = kit?.clone('floor_concrete');
        if (f) {
          f.position.set(x, 0, z);
          scene.add(f);
        }
      }
    }
    if (!kit?.has('wall_full_ext')) {
      const wall = new THREE.Mesh(new THREE.PlaneGeometry(14, 3), new THREE.MeshStandardMaterial({ color: 0x6b3e2a, roughness: 0.95 }));
      wall.position.set(0, 1.5, -1.1);
      scene.add(wall);
    }
    if (!kit?.has('floor_concrete')) {
      const floor = new THREE.Mesh(new THREE.PlaneGeometry(14, 8).rotateX(-Math.PI / 2), new THREE.MeshStandardMaterial({ color: 0x4a4d58 }));
      floor.receiveShadow = true;
      scene.add(floor);
    }
    scene.traverse((o) => ((o as THREE.Mesh).receiveShadow = true));

    scene.add(new THREE.HemisphereLight(0x9ab8d0, 0x141b33, 0.55));
    const key = new THREE.SpotLight(0xffd6a8, 45, 12, 0.4, 0.6, 1.5);
    key.position.set(1.6, 3.4, 3.2); // from the camera's side the character turns toward
    key.target.position.set(0, 1, 0);
    key.castShadow = true;
    key.shadow.mapSize.set(1024, 1024);
    key.shadow.bias = -0.0004;
    scene.add(key, key.target);
    // a soft light on the face, so the mask reads under the hood
    const face = new THREE.SpotLight(0xfff0dc, 14, 5, 0.22, 0.7, 1.5);
    face.position.set(0.6, 1.7, 2.4);
    face.target.position.set(0, 1.45, 0);
    scene.add(face, face.target);
    // teal rim from behind, so the dark suit separates from the wall
    const rim = new THREE.SpotLight(0x2fd0c0, 18, 6, 0.32, 0.6, 1.5);
    rim.position.set(-1.4, 2.8, -1.2);
    rim.target.position.set(0, 1.2, 0);
    scene.add(rim, rim.target);

    const pivot = new THREE.Group();
    scene.add(pivot);
    let ch: CharInstance | null = kit?.character('player') ?? null;
    if (ch) {
      pivot.add(ch.root);
      for (const m of ch.meshes) m.castShadow = true;
      // The idle clip looks around (hips ~56°, head ~57°, legs counter-rotating, arms swinging), which reads
      // as a dance on a still screen. Here he just stands: hips, legs, spine and head in the rig's rest
      // stance, arms held in the idle's relaxed first frame, and only a slow breath in the chest (below).
      // The whole body turns three-quarters through the turntable instead.
      const idle = ch.actions.get('idle')?.getClip();
      const arms = /Shoulder|Arm|ForeArm|Hand/;
      if (idle) {
        const held = idle.tracks
          .filter((t) => arms.test(t.name.split('.')[0]))
          .map((t) => {
            const n = t.getValueSize();
            const v = Array.from(t.values.slice(0, n));
            const T = t.constructor as new (name: string, times: number[], values: number[]) => THREE.KeyframeTrack;
            return new T(t.name, [0, idle.duration], [...v, ...v]);
          });
        ch.mixer.clipAction(new THREE.AnimationClip('locker_stand', idle.duration, held)).play();
      } else play(ch, 'idle', 0);
    } else {
      const body = new THREE.Mesh(new THREE.CapsuleGeometry(0.28, 1.1, 6, 16), new THREE.MeshStandardMaterial({ color: 0x2b2d36 }));
      body.position.y = 0.85;
      pivot.add(body);
    }
    // breathing: a slow, small lean of the upper spine (about 1.2° each way over ~4 s)
    const chest = ch?.root.getObjectByName('Spine01') ?? null;
    const chestRest = chest?.quaternion.clone() ?? null;
    const breath = new THREE.Quaternion();
    const breathAxis = new THREE.Vector3(1, 0, 0);
    let outfit: Outfit | null = null;
    const redress = (l: Loadout) => {
      if (!ch) return;
      undress(outfit);
      outfit = dress(ch, kit, l);
    };
    redress(cur);
    (window as unknown as { rjLocker: unknown }).rjLocker = { get ch() { return ch; }, cam, scene, THREE }; // console debugging

    // ---------- item pictures ----------
    const thumbs = new ThumbRenderer(kit);
    const pic = (piece: string | null, view: ThumbView) => (piece ? thumbs.get(piece, view) : '');
    const maskPic = (id: Loadout['mask']) => pic(MASK_PIECE[id], 'front');
    const weaponPic = (id: Loadout['weapon']) => pic(WEAPONS[id].model, 'side');
    // the suit has no model of its own: a drawn jacket stands in
    const SUIT_ICON = `data:image/svg+xml,${encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path d="M20 10 L32 18 L44 10 L56 20 L52 56 L12 56 L8 20 Z" fill="#2b2d36" stroke="#8a93a8" stroke-width="2"/><path d="M32 18 L26 40 L32 56 L38 40 Z" fill="#e8e2d0"/><path d="M32 22 L29 38 L32 46 L35 38 Z" fill="#2f8f7a"/></svg>')}`;
    const armorPic = (id: Loadout['armor']) => (id === 'suit' ? SUIT_ICON : pic(VEST_PIECE[id], 'front'));
    const gadgetPic = (id: GadgetId) => pic(GADGETS[id].model, 'three');

    // ---------- DOM: header, card column, footer ----------
    root.insertAdjacentHTML(
      'beforeend',
      `<div class="locker-head">
         <div><button class="job"${nextJob ? '' : ' disabled'} title="Next job (Tab)">${title}${nextJob ? ' <span class="next">▸ next job <kbd>Tab</kbd></span>' : ''}</button><h1>Kit up</h1></div>
         <div class="cash"><div class="amt">${money(progress.cash)}</div><div class="dim">${progress.jobs} job${progress.jobs === 1 ? '' : 's'} banked${UNLOCK_ALL ? ' · shop closed: everything unlocked for testing' : ''}</div></div>
       </div>
       <div class="locker-col"></div>
       <div class="locker-foot">
         <div class="dim">Drag to turn · Zip ties ×4 always come along · <kbd>V</kbd> shouts civilians down</div>
         <button class="go">Start the job <kbd>Enter</kbd></button>
       </div>`,
    );
    const col = root.querySelector('.locker-col') as HTMLDivElement;

    const SLOTS: { id: SlotId; label: string; key?: string }[] = [
      { id: 'weapon', label: 'Weapon' },
      { id: 'gadget0', label: 'Gadget', key: '1' },
      { id: 'gadget1', label: 'Gadget', key: '2' },
      { id: 'armor', label: 'Armor' },
      { id: 'mask', label: 'Mask' },
    ];

    const unlockTag = (price: number) => (price ? `${money(price)}${UNLOCK_ALL ? ' · unlocked' : ''}` : 'Starter');
    const gname = (id: GadgetId) => `${GADGETS[id].name}${GADGETS[id].charges > 0 ? ` ×${GADGETS[id].charges}` : ''}`;

    /** What a card shows for the current pick. */
    const valueOf = (s: SlotId, l: Loadout): { name: string; line: string; thumb: string } => {
      if (s === 'mask') return { name: MASKS[l.mask].name, line: MASKS[l.mask].blurb, thumb: maskPic(l.mask) };
      if (s === 'weapon') return { name: WEAPONS[l.weapon].name, line: WEAPONS[l.weapon].stats, thumb: weaponPic(l.weapon) };
      if (s === 'armor') return { name: ARMORS[l.armor].name, line: ARMORS[l.armor].blurb, thumb: armorPic(l.armor) };
      const g = l.gadgets[s === 'gadget0' ? 0 : 1];
      return g ? { name: gname(g), line: GADGETS[g].answers, thumb: gadgetPic(g) } : { name: 'Empty', line: 'Pick a gadget for this key', thumb: '' };
    };

    const optionsFor = (s: SlotId): Option[] => {
      if (s === 'mask')
        return Object.values(MASKS).map((m) => ({
          id: m.id,
          name: m.name,
          line: m.blurb,
          blurb: '',
          thumb: maskPic(m.id),
          tag: !m.unlock ? 'Starter' : progress.ratings.includes(m.unlock) ? `Earned: ${m.unlock}` : `Earn ${m.unlock}${UNLOCK_ALL ? ' · unlocked' : ''}`,
        }));
      if (s === 'weapon') return Object.values(WEAPONS).map((w) => ({ id: w.id, name: w.name, line: w.stats, blurb: w.role, thumb: weaponPic(w.id), tag: unlockTag(w.unlock), disabled: w.unavailable }));
      if (s === 'armor') return Object.values(ARMORS).map((a) => ({ id: a.id, name: a.name, line: a.blurb, blurb: '', thumb: armorPic(a.id), tag: unlockTag(a.unlock) }));
      const i = s === 'gadget0' ? 0 : 1;
      const other = cur.gadgets[1 - i];
      return [
        { id: '', name: 'Empty', line: 'Leave this key free.', blurb: '', thumb: '', tag: '' },
        ...Object.values(GADGETS).map((g) => ({
          id: g.id,
          name: gname(g.id),
          line: g.answers,
          blurb: g.how,
          thumb: gadgetPic(g.id),
          tag: unlockTag(g.unlock),
          disabled: g.unavailable,
          note: g.id === other ? `on key ${2 - i}: swaps` : undefined,
        })),
      ];
    };

    const valueId = (s: SlotId, l: Loadout): string => (s === 'mask' ? l.mask : s === 'weapon' ? l.weapon : s === 'armor' ? l.armor : (l.gadgets[s === 'gadget0' ? 0 : 1] ?? ''));

    const apply = (s: SlotId, id: string, l: Loadout): Loadout => {
      const n: Loadout = { ...l, gadgets: [...l.gadgets] as Loadout['gadgets'] };
      if (s === 'mask') n.mask = id as Loadout['mask'];
      else if (s === 'weapon') n.weapon = id as Loadout['weapon'];
      else if (s === 'armor') n.armor = id as Loadout['armor'];
      else {
        const i = s === 'gadget0' ? 0 : 1;
        const g = (id || null) as GadgetId | null;
        if (g && n.gadgets[1 - i] === g) n.gadgets[1 - i] = n.gadgets[i]; // swap
        n.gadgets[i] = g;
      }
      return n;
    };

    const img = (src: string, cls: string) => (src ? `<img class="${cls}" src="${src}" alt="">` : `<div class="${cls} none"></div>`);

    let open: SlotId | null = null;
    const render = () => {
      col.innerHTML = SLOTS.map((s) => {
        const v = valueOf(s.id, cur);
        const badge = s.key ? `<kbd class="key">${s.key}</kbd>` : '';
        let drawer = '';
        if (open === s.id) {
          const opts = optionsFor(s.id);
          const on = valueId(s.id, cur);
          drawer = `<div class="drawer">${opts
            .map(
              (o) => `<button class="tile ${o.id === on ? 'on' : ''}" data-id="${o.id}" ${o.disabled ? 'disabled' : ''} title="${o.disabled ?? o.blurb}">
                ${img(o.thumb, 'pic')}<div class="tn">${o.name}</div><div class="tt">${o.disabled ?? o.note ?? o.tag}</div></button>`,
            )
            .join('')}</div><div class="detail"></div>`;
        }
        return `<div class="card ${open === s.id ? 'open' : ''}" data-s="${s.id}">
          <button class="head">${img(v.thumb, 'pic')}
            <div class="txt"><div class="lbl">${s.label}${badge}</div><div class="val">${v.name}</div><div class="line">${v.line}</div></div>
            <span class="chev">${open === s.id ? '▴' : '▾'}</span></button>${drawer}</div>`;
      }).join('');
      col.querySelectorAll<HTMLElement>('.card').forEach((card) => {
        const s = card.dataset.s as SlotId;
        card.querySelector('.head')!.addEventListener('click', () => {
          open = open === s ? null : s;
          redress(cur);
          render();
        });
        const detail = card.querySelector('.detail') as HTMLDivElement | null;
        const opts = open === s ? optionsFor(s) : [];
        const show = (o: Option | undefined) => {
          if (detail && o) detail.innerHTML = `<b>${o.name}</b>${o.line ? ` · ${o.line}` : ''}${o.blurb ? `<div class="dim">${o.blurb}</div>` : ''}`;
        };
        show(opts.find((o) => o.id === valueId(s, cur)));
        card.querySelectorAll<HTMLButtonElement>('.tile').forEach((b) => {
          const o = opts.find((q) => q.id === b.dataset.id);
          // hover previews it on the character (weapon, armor, mask) and in the detail line; click equips it
          b.addEventListener('mouseenter', () => {
            show(o);
            redress(apply(s, b.dataset.id!, cur));
          });
          b.addEventListener('click', () => {
            cur = apply(s, b.dataset.id!, cur);
            open = null;
            redress(cur);
            render();
          });
        });
        card.querySelector('.drawer')?.addEventListener('mouseleave', () => {
          redress(cur);
          show(opts.find((o) => o.id === valueId(s, cur)));
        });
      });
    };
    render();

    // ---------- loop, input, teardown ----------
    const REST_YAW = 0.5; // three-quarters toward the camera (about 28°), turned toward the cards
    let yaw = REST_YAW;
    let dragging = false;
    let lastX = 0;
    let idle = 0;
    const canvas = renderer.domElement;
    canvas.addEventListener('pointerdown', (e: PointerEvent) => {
      dragging = true;
      lastX = e.clientX;
      canvas.setPointerCapture(e.pointerId);
    });
    canvas.addEventListener('pointermove', (e: PointerEvent) => {
      if (!dragging) return;
      yaw += (e.clientX - lastX) * 0.01;
      lastX = e.clientX;
      idle = 0;
    });
    canvas.addEventListener('pointerup', () => (dragging = false));
    canvas.addEventListener('click', () => {
      if (open) {
        open = null;
        redress(cur);
        render();
      }
    });

    const resize = () => {
      const w = window.innerWidth;
      const h = window.innerHeight;
      renderer.setSize(w, h);
      cam.aspect = w / h;
      // wide: the character stands left of centre, clear of the card column; narrow: centred above the cards
      const wide = cam.aspect >= 1.15;
      const dist = wide ? 5.0 : 5.6 * Math.pow(1.15 / cam.aspect, 0.8);
      // the camera stays in front of the character and only its aim moves right, so he isn't seen from the side
      const shift = wide ? 1.05 * Math.min(1.4, cam.aspect / 1.6) : 0;
      cam.position.set(0.2, 1.35, dist);
      cam.lookAt(shift, wide ? 0.95 : 0.55, 0);
      cam.updateProjectionMatrix();
    };
    resize();
    window.addEventListener('resize', resize);

    let raf = 0;
    let last = performance.now();
    const loop = (now: number) => {
      raf = requestAnimationFrame(loop);
      const dt = Math.min(0.1, (now - last) / 1000);
      last = now;
      idle += dt;
      // left alone, ease back to the three-quarter pose (no sway: it would slide the feet)
      if (!dragging && idle > 3) yaw += (REST_YAW - yaw) * Math.min(1, dt * 1.5);
      pivot.rotation.y = yaw;
      ch?.mixer.update(dt);
      if (chest && chestRest) chest.quaternion.copy(chestRest).multiply(breath.setFromAxisAngle(breathAxis, Math.sin(now / 650) * 0.021));
      renderer.render(scene, cam);
    };
    raf = requestAnimationFrame(loop);

    const onKey = (e: KeyboardEvent) => {
      if (e.code === 'Enter' || e.code === 'NumpadEnter') go();
      else if (e.code === 'Tab' && nextJob) {
        e.preventDefault();
        cycleJob();
      } else if (e.code === 'Escape' && open) {
        open = null;
        redress(cur);
        render();
      }
    };
    const go = () => {
      cancelAnimationFrame(raf);
      window.removeEventListener('keydown', onKey);
      window.removeEventListener('resize', resize);
      renderer.dispose();
      thumbs.dispose();
      root.remove();
      ch = null;
      const l = cleanLoadout(cur);
      save(l);
      resolve(l);
    };
    root.querySelector('.go')!.addEventListener('click', go);
    // job board (rj-street): the job name cycles through src/data/jobs.ts
    const jobEl = root.querySelector('.locker-head .job') as HTMLButtonElement;
    const cycleJob = () => {
      if (!nextJob) return;
      const t = nextJob();
      jobEl.firstChild!.textContent = t;
    };
    jobEl.addEventListener('click', cycleJob);
    window.addEventListener('keydown', onKey);
  });
}
