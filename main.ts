// news-image-20261129 entry: copies the finished front page to the
// directory the grader reads. The image itself is drawn by
// tools/make_image.py (pure Pillow, no network, deterministic) and
// stored as entry.png beside this file.
//
// Local check: mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const outDir =
  process.env.MAKEFUN_OUTPUT_DIR ?? process.env.OUTPUT_DIR ?? "/output";
mkdirSync(outDir, { recursive: true });

const src = new URL("./entry.png", import.meta.url);
if (!existsSync(src)) {
  throw new Error("entry.png is missing next to main.ts");
}
const bytes = statSync(src).size;
if (bytes > 1048576) {
  throw new Error(`entry.png is ${bytes} bytes, over the 1 MiB cap`);
}
const dest = join(outDir, "entry.png");
copyFileSync(src, dest);
console.log(`entry image ready at ${dest} (${bytes} bytes)`);
