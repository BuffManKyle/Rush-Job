// Hold-to-interact (E), as data. Each verb has a duration, a noise radius and interrupt rules.
// Adding an action = a row here + an effect case in sim/interact.ts.
import { T } from '../tuning';

export type InterruptRule =
  | 'release' // letting go of E cancels
  | 'move' // walking away / moving cancels
  | 'seen'; // being at full suspicion of any observer cancels

export interface InteractionDef {
  id: string;
  label: string;
  time: number; // seconds of holding
  noise: number; // radius emitted when the action starts (0 = silent)
  noiseContinuous?: boolean; // re-emit every second while held
  noiseOnComplete?: number; // radius emitted when it finishes (e.g. smashed glass)
  interrupt: InterruptRule[];
  keepProgress?: boolean; // progress survives a cancel (resume later)
  requiresMask?: boolean;
}

export const INTERACTIONS: Record<string, InteractionDef> = {
  door_open: { id: 'door_open', label: 'Open', time: T.doors.openTime, noise: 0, interrupt: ['release'] },
  door_close: { id: 'door_close', label: 'Close', time: T.doors.openTime, noise: 0, interrupt: ['release'] },
  lockpick: { id: 'lockpick', label: 'Pick lock', time: T.doors.lockpickTime, noise: 0, interrupt: ['release', 'move'], keepProgress: true },
  case_smash: { id: 'case_smash', label: 'Smash case', time: 0.6, noise: 0, noiseOnComplete: T.noise.smashGlass, interrupt: ['release'], requiresMask: true },
  takedown: { id: 'takedown', label: 'Take down', time: T.takedown.time, noise: 0, interrupt: ['release'], requiresMask: true },
  zip_tie: { id: 'zip_tie', label: 'Zip-tie', time: T.takedown.zipTieTime, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  answer_pager: { id: 'answer_pager', label: 'Answer pager', time: T.pager.answerTime, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  bag_pickup: { id: 'bag_pickup', label: 'Pick up bag', time: 0.3, noise: 0, interrupt: ['release'] },
  read_note: { id: 'read_note', label: 'Read sticky note', time: 1, noise: 0, interrupt: ['release'] },
  safe_code: { id: 'safe_code', label: 'Enter safe code', time: 3, noise: 0, interrupt: ['release', 'move'] },
  safe_loot: { id: 'safe_loot', label: 'Bag the gold', time: 2, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  leave: { id: 'leave', label: 'Get in the van and go', time: 1, noise: 0, interrupt: ['release', 'move'] },
  // bank (rj-street): vault door and loot shelves (src/sim/loot.ts LOOT_PILES)
  vault_code: { id: 'vault_code', label: 'Enter the vault code', time: 4, noise: 0, interrupt: ['release', 'move'] },
  bag_cash: { id: 'bag_cash', label: 'Bag the cash', time: 2, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  bag_gold: { id: 'bag_gold', label: 'Bag the gold', time: 2.5, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  bag_box: { id: 'bag_box', label: 'Pry open the deposit box', time: 3, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  bag_drive: { id: 'bag_drive', label: 'Pull the server drive', time: 2, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  bag_loot: { id: 'bag_loot', label: 'Bag loot', time: 1.5, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  // gadgets (src/data/loadout.ts): offered only when the gadget is in a slot
  case_cut: { id: 'case_cut', label: 'Cut the glass (quiet)', time: T.gadgets.glassCutter.time, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  body_bag: { id: 'body_bag', label: 'Body-bag him', time: T.gadgets.bodyBag.time, noise: 0, interrupt: ['release', 'move'], requiresMask: true },
  breaker: { id: 'breaker', label: 'Kill the power', time: T.power.breakerTime, noise: 0, interrupt: ['release', 'move'] },
  // security room (src/sim/security.ts)
  loop_feed: { id: 'loop_feed', label: 'Loop the camera feed', time: T.security.loopTime, noise: 0, interrupt: ['release', 'move', 'seen'] },
  cut_wire: { id: 'cut_wire', label: 'Cut the camera wire', time: T.security.wireCutTime, noise: 0, interrupt: ['release', 'move', 'seen'] },
};

/** Which gadget an interaction needs in a slot (the HUD shows its model in hand while you hold E). */
export const INTERACTION_TOOL: Record<string, string> = {
  case_cut: 'glass_cutter',
  body_bag: 'body_bags',
  lockpick: 'lockpick_kit',
};
