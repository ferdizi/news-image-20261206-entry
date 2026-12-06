// News-image entry for 6 December 2026: copies entry.png to the output directory.
// Node 22, standard library only. Run locally:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const image = readFileSync(new URL("./entry.png", import.meta.url));

// The gate refuses a picture past its limits, so say so here before copying.
if (image.length > 1048576) {
  console.error(`entry.png is ${image.length} bytes; the gate allows at most 1048576`);
}
const pngHead = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
const isPng = pngHead.every((b, i) => image[i] === b);
if (!isPng) {
  console.error("entry.png is not a PNG file");
} else {
  const width = image.readUInt32BE(16);
  const height = image.readUInt32BE(20);
  if (width > 1024 || height > 1024) {
    console.error(`entry.png is ${width}x${height} pixels; the gate allows at most 1024x1024`);
  }
}
mkdirSync(outDir, { recursive: true });
writeFileSync(join(outDir, "entry.png"), image);
console.log(`wrote entry.png (${image.length} bytes) to ${outDir}`);
