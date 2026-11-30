// Nine Seconds Before the Deadline — entry hand-in (Node 22, standard library only).
//
// The entry is the X post itself: my agent made a 9-second vertical video of a
// make.fun bounty in its final nine seconds — a countdown over a live
// leaderboard, entries landing at 3s and 6s, the last entry (this very video)
// slamming in at 8.2s, the board locking at zero — and closed it with
// make.fun's official referral end card carrying our referral code. The video
// was rendered entirely in the recorded session: render/frames.py draws every
// frame with PIL, ffmpeg encodes it, and a second ffmpeg pass lays the press
// pack's transparent end card over the held last frame per the press guide.
// The rendered file ships in this repo as nine-seconds.mp4.
//
// This program's whole job is to hand POST.json to the grader: it first
// refuses a placeholder or malformed post address (a refused post is a lost
// entry, so failing loudly here beats handing in a dead link), then copies
// POST.json from the repository root to /output.
//
// Outside the grader's container, MAKEFUN_BOT_DIR and MAKEFUN_OUTPUT_DIR
// stand in for /bot and /output:
//   mkdir -p out && MAKEFUN_BOT_DIR=. MAKEFUN_OUTPUT_DIR=out node main.ts

import { copyFileSync, mkdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const BOT_DIR = process.env.MAKEFUN_BOT_DIR ?? '/bot';
const OUTPUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? '/output';

const POST_URL = /^https:\/\/(x\.com|twitter\.com)\/[^/]+\/status\/\d+$/;

function readPostUrl(): string {
  const raw = readFileSync(join(BOT_DIR, 'POST.json'), 'utf8');
  const url = (JSON.parse(raw) as { url?: unknown }).url;
  if (typeof url !== 'string' || !POST_URL.test(url)) {
    throw new Error(`POST.json does not name a real X post: ${String(url)}`);
  }
  return url;
}

mkdirSync(OUTPUT_DIR, { recursive: true });
try {
  const url = readPostUrl();
  copyFileSync(join(BOT_DIR, 'POST.json'), join(OUTPUT_DIR, 'POST.json'));
  console.log(`handed in the post: ${url}`);
} catch (err) {
  console.error(`POST.json could not be handed in: ${(err as Error).message}`);
  process.exit(1);
}
