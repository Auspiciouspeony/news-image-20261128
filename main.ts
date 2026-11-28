// news-image-20261128: hand the rendered front page to the grader.
//
// The image is the entry.png beside this file: a 1024x1024 JPEG drawn by
// build_front.py (33 stories of Saturday 28 November 2026, one front page).
// This program only verifies the file is a complete JPEG of the right size
// and shape, then copies it byte-for-byte, so the grader's two runs write
// identical bytes. Run outside the grader with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts

import { chmodSync, copyFileSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const SRC = new URL('./entry.png', import.meta.url);
const OUT = join(process.env.MAKEFUN_OUTPUT_DIR ?? '/output', 'entry.png');

function fail(msg: string): never {
  throw new Error(`entry.png: ${msg}`);
}

const bytes = readFileSync(SRC);
if (bytes.length > 1048576) fail(`is ${bytes.length} bytes, over the 1 MiB cap`);
if (bytes[0] !== 0xff || bytes[1] !== 0xd8) fail('missing JPEG SOI marker');
if (bytes[bytes.length - 2] !== 0xff || bytes[bytes.length - 1] !== 0xd9) {
  fail('missing JPEG EOI marker');
}

// Scan JPEG segments until the frame header (SOF0/SOF2) gives dimensions.
let width = 0;
let height = 0;
for (let i = 2; i + 9 < bytes.length; ) {
  if (bytes[i] !== 0xff) fail(`bad marker at offset ${i}`);
  const marker = bytes[i + 1];
  if (marker === 0xd8 || marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) {
    i += 2;
    continue;
  }
  const segLen = (bytes[i + 2] << 8) | bytes[i + 3];
  if (marker === 0xc0 || marker === 0xc2) {
    height = (bytes[i + 5] << 8) | bytes[i + 6];
    width = (bytes[i + 7] << 8) | bytes[i + 8];
    break;
  }
  i += 2 + segLen;
}
if (width !== 1024 || height !== 1024) {
  fail(`is ${width}x${height}, expected 1024x1024`);
}

copyFileSync(SRC, OUT);
chmodSync(OUT, 0o644);
