import { readFile } from "node:fs/promises";

const manifest = JSON.parse(await readFile(new URL("manifest.json", import.meta.url), "utf8"));
const api = new URL(process.argv[2] ?? "http://localhost:3000");
const models = process.argv.length > 3 ? process.argv.slice(3)
  : ["mobileclip2-s0", "mobileclip2-s2", "openclip-convnext-large-320", "mobileclip2-s2-finetuned"];
const rows = [];

async function analyze(filename, image, model) {
  const form = new FormData();
  form.set("model", model);
  form.set("image", new Blob([image], { type: "image/jpeg" }), filename);
  const start = performance.now();
  const reply = await fetch(new URL("/api/analyze", api), {
    method: "POST", body: form, signal: AbortSignal.timeout(90_000),
  });
  const result = await reply.json();
  if (!reply.ok || result.model_id !== model || result.similarities?.length !== 11
      || !(result.connector === null || typeof result.connector === "string")) {
    throw new Error(`${filename}, ${model}: HTTP ${reply.status} ${JSON.stringify(result)}`);
  }
  return { connector: result.connector, elapsedMs: performance.now() - start };
}

// Load weights and embed references before measuring request times.
const warmup = manifest[0].image;
const warmupImage = await readFile(new URL(warmup, import.meta.url));
for (const model of models) await analyze(warmup, warmupImage, model);

for (const item of manifest) {
  const image = await readFile(new URL(item.image, import.meta.url));
  const row = { image: item.image, expected: item.connector, capture: item.capture };
  for (const model of models) {
    row[model] = await analyze(item.image, image, model);
  }
  rows.push(row);
}

function summarize(images) {
  return models.map((model) => {
    const correct = images.filter((row) => row[model].connector === row.expected).length;
    const undecided = images.filter((row) => row[model].connector === null).length;
    const meanMs = Math.round(images.reduce((sum, row) => sum + row[model].elapsedMs, 0) / images.length);
    return { model, correct, incorrect: images.length - correct - undecided, undecided, total: images.length, meanMs };
  });
}

console.log(JSON.stringify({
  results: rows,
  summary: summarize(rows),
  verifiedPhones: summarize(rows.filter((row) => row.capture === "phone")),
}, null, 2));
