/**
 * Interest matching: cosine between the visitor's text and each position, both
 * embedded with multilingual-e5-small. Position vectors come from the weekly build
 * (embeddings.bin); the visitor's text is embedded in the browser (embedder.ts).
 *
 * FIT thresholds: e5 cosines sit in a narrow band (~0.75-0.90). The values below
 * were chosen on hand-labelled (interest, position) pairs; see FIT_NOTE.
 */
export const FIT = { strong: 0.815, some: 0.765 };
export const FIT_NOTE = "tuned on 30 hand-labelled pairs in site/test/fixtures/fit-pairs.json (28/30 agree)";

export interface Embeddings { n: number; dim: number; get(i: number): Float32Array }

export function readEmbeddings(buf: ArrayBuffer): Embeddings {
  const dv = new DataView(buf);
  const n = dv.getUint32(0, true), dim = dv.getUint32(4, true);
  const scales = new Float32Array(n);
  for (let i = 0; i < n; i++) scales[i] = dv.getFloat32(8 + 4 * i, true);
  const q = new Int8Array(buf, 8 + 4 * n, n * dim);
  return {
    n, dim,
    get(i: number) {
      const v = new Float32Array(dim);
      for (let j = 0; j < dim; j++) v[j] = q[i * dim + j] * scales[i];
      return v;
    },
  };
}

/** readEmbeddings for a file that may be damaged: null when the size doesn't match its header. */
export function safeReadEmbeddings(buf: ArrayBuffer): Embeddings | null {
  if (buf.byteLength < 8) return null;
  const dv = new DataView(buf);
  const n = dv.getUint32(0, true), dim = dv.getUint32(4, true);
  if (buf.byteLength !== 8 + 4 * n + n * dim) return null;
  return readEmbeddings(buf);
}

/** The interest text goes in the URL fragment: it stays in the browser, even on reload. */
export const interestHash = (t: string): string => (t ? "#i=" + encodeURIComponent(t) : "");
export function readInterestHash(hash: string): string {
  const m = /^#i=(.*)$/.exec(hash);
  try { return m ? decodeURIComponent(m[1]) : ""; } catch { return ""; }
}

function cosine(a: ArrayLike<number>, b: ArrayLike<number>): number {
  let ab = 0, aa = 0, bb = 0;
  for (let i = 0; i < a.length; i++) { ab += a[i] * b[i]; aa += a[i] * a[i]; bb += b[i] * b[i]; }
  return ab / (Math.sqrt(aa * bb) || 1);
}

export function rank(query: Float32Array, emb: Embeddings, ids: number[]): { i: number; score: number }[] {
  return ids.map((i) => ({ i, score: cosine(query, emb.get(i)) })).sort((a, b) => b.score - a.score);
}

export function fitLabel(score: number): "strong" | "some" | "weak" {
  return score >= FIT.strong ? "strong" : score >= FIT.some ? "some" : "weak";
}

export function nearestFields(query: Float32Array, fieldVecs: Record<string, number[]>, n = 2): string[] {
  return Object.entries(fieldVecs).map(([id, v]) => [id, cosine(query, v)] as const)
    .sort((a, b) => b[1] - a[1]).slice(0, n).map(([id]) => id);
}

export function resultsMessage(r: { state: "loading" | "ready" | "failed"; strong: number; some: number }): string {
  if (r.state === "loading") return "Loading the matching model (first time only)…";
  if (r.state === "failed") return "Interest matching isn't available right now. You can still filter by field.";
  if (r.strong === 0) return "No open positions fit strongly. These come closest.";
  return r.strong === 1 ? "1 open position fits you well" : `${r.strong} open positions fit you well`;
}
