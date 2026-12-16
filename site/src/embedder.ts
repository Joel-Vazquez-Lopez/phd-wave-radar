/** Embeds the visitor's interest text in the browser. Nothing is sent to a server;
 *  only the model files are downloaded (once, then cached by the browser). */
let extractor: Promise<(text: string, opts: object) => Promise<{ data: Float32Array }>> | null = null;

export async function embedQuery(text: string): Promise<Float32Array> {
  if (!extractor) {
    extractor = import("@huggingface/transformers").then(({ pipeline }) =>
      pipeline("feature-extraction", "Xenova/multilingual-e5-small", { dtype: "q8" }) as never);
  }
  try {
    const run = await extractor;
    const out = await run("query: " + text, { pooling: "mean", normalize: true });
    return out.data;
  } catch (e) {
    extractor = null;
    throw e;
  }
}
