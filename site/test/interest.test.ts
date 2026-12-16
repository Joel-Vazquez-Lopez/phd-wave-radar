import { describe, expect, it } from "vitest";
import { FIT, fitLabel, nearestFields, rank, readEmbeddings, resultsMessage } from "../src/interest";

function buffer(rows: number[][]): ArrayBuffer {
  const n = rows.length, dim = rows[0].length;
  const buf = new ArrayBuffer(8 + 4 * n + n * dim);
  const dv = new DataView(buf);
  dv.setUint32(0, n, true); dv.setUint32(4, dim, true);
  rows.forEach((r, i) => {
    const scale = Math.max(...r.map(Math.abs)) / 127;
    dv.setFloat32(8 + 4 * i, scale, true);
    r.forEach((x, j) => dv.setInt8(8 + 4 * n + i * dim + j, Math.round(x / scale)));
  });
  return buf;
}

describe("interest matching", () => {
  const emb = readEmbeddings(buffer([[1, 0, 0], [0.6, 0.8, 0], [0, 0, 1]]));

  it("reads the int8 file", () => {
    expect([emb.n, emb.dim]).toEqual([3, 3]);
    expect(emb.get(1)[1]).toBeCloseTo(0.8, 1);
  });

  it("ranks by cosine, best first, only over the given rows", () => {
    const r = rank(new Float32Array([1, 0, 0]), emb, [0, 1, 2]);
    expect(r.map((x) => x.i)).toEqual([0, 1, 2]);
    expect(rank(new Float32Array([1, 0, 0]), emb, [2, 1]).map((x) => x.i)).toEqual([1, 2]);
  });

  it("labels fit by thresholds", () => {
    expect(fitLabel(FIT.strong)).toBe("strong");
    expect(fitLabel(FIT.some)).toBe("some");
    expect(fitLabel(FIT.some - 0.001)).toBe("weak");
  });

  it("maps a query to its nearest fields", () => {
    expect(nearestFields(new Float32Array([0, 1, 0]), { a: [1, 0, 0], b: [0, 1, 0], c: [0.7, 0.7, 0] }, 2)).toEqual(["b", "c"]);
  });

  it("explains no strong matches and load failure in plain words", () => {
    expect(resultsMessage({ state: "ready", strong: 0, some: 3 })).toBe("No open positions fit strongly. These come closest.");
    expect(resultsMessage({ state: "ready", strong: 5, some: 2 })).toBe("5 open positions fit you well");
    expect(resultsMessage({ state: "ready", strong: 1, some: 0 })).toBe("1 open position fits you well");
    expect(resultsMessage({ state: "failed", strong: 0, some: 0 })).toBe("Interest matching isn't available right now. You can still filter by field.");
    expect(resultsMessage({ state: "loading", strong: 0, some: 0 })).toBe("Loading the matching model (first time only)…");
  });
});

import pairs from "./fixtures/fit-pairs.json";

describe("fit thresholds", () => {
  it("agree with at least 27 of the 30 hand-labelled pairs", () => {
    const agree = pairs.filter((p) => fitLabel(p.score) === p.fit).length;
    expect(agree).toBeGreaterThanOrEqual(27);
  });
});

describe("damaged embeddings file", () => {
  it("returns null instead of throwing", async () => {
    const { safeReadEmbeddings } = await import("../src/interest");
    const buf = new ArrayBuffer(8);
    new DataView(buf).setUint32(0, 1000, true); new DataView(buf).setUint32(4, 384, true);
    expect(safeReadEmbeddings(buf)).toBeNull();
  });
});

describe("interest in the address", () => {
  it("lives after #, which browsers never send to the server", async () => {
    const { interestHash, readInterestHash } = await import("../src/interest");
    expect(interestHash("speech & language")).toBe("#i=speech%20%26%20language");
    expect(readInterestHash("#i=speech%20%26%20language")).toBe("speech & language");
    expect(readInterestHash("")).toBe("");
  });
});
