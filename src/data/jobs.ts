// The job board (owner: rj-street): which heists exist and their Tiled maps, in unlock order.
// main.ts loads the chosen one; the loadout screen's job name cycles through them; ?job=<id> picks one.
import glintTmj from '../../levels/glint.tmj?raw';
import bankTmj from '../../levels/bank.tmj?raw';

export interface Job {
  id: string;
  title: string;
  tmj: string;
}

export const JOBS: Job[] = [
  { id: 'glint', title: 'Glint & Sons Jewelers', tmj: glintTmj },
  { id: 'bank', title: 'Third Most Trusted Bank', tmj: bankTmj },
];

const KEY = 'rj.job';

/** ?job=<id>, else the last job picked in this browser, else the first. */
export function startingJob(): Job {
  const want = new URLSearchParams(location.search).get('job') ?? safeGet();
  return JOBS.find((j) => j.id === want) ?? JOBS[0];
}

export function rememberJob(j: Job): void {
  try {
    localStorage.setItem(KEY, j.id);
  } catch {
    /* private window */
  }
  const url = new URL(location.href);
  url.searchParams.set('job', j.id);
  history.replaceState(null, '', url);
}

function safeGet(): string | null {
  try {
    return localStorage.getItem(KEY);
  } catch {
    return null;
  }
}
