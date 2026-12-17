import assert from "node:assert/strict";
import { createHash } from "node:crypto";
import { readFileSync } from "node:fs";

const EXPECTED = {
  "data/ssa-period-life-table-2023.csv": "e1c6d05d9206d9ea780d265f16b5bc8cb6fe38fb5541508c3510eb665e05d2c3",
  "data/ons-uk-period-life-table-2022-2024.csv": "69b6dcf73bc8110631a17f215bf653f329f16f8a1a245a0a4f81bdf1d117c90a",
  "data/un-wpp-2024-life-table.json": "2db96c6607424f9a72e63e62e9a0a13ac05ccf6f9f63dc3958b7a6296380c00b"
};

for (const [rel, expected] of Object.entries(EXPECTED)) {
  const actual = createHash("sha256").update(readFileSync(new URL("../" + rel, import.meta.url))).digest("hex");
  assert.equal(actual, expected, `SHA-256 mismatch for ${rel}`);
  console.log(`OK  ${rel}  ${actual}`);
}
