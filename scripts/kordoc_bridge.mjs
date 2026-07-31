#!/usr/bin/env node
/** JSON-lines bridge: Python calls only the public kordoc APIs through this file. */
import { compare, fillForm, markdownToHwpx, parse } from "kordoc";

const readRequest = async () => {
  let raw = "";
  for await (const chunk of process.stdin) raw += chunk;
  return JSON.parse(raw);
};

const toBuffer = (base64) => Buffer.from(base64, "base64");
const toBase64 = (value) => Buffer.from(value).toString("base64");

try {
  const request = await readRequest();
  let result;
  if (request.operation === "parse") {
    result = await parse(toBuffer(request.buffer));
    if (!result.success) throw new Error(result.error);
    result = { markdown: result.markdown, metadata: result.metadata ?? {}, warnings: result.warnings ?? [] };
  } else if (request.operation === "markdownToHwpx") {
    result = { buffer: toBase64(await markdownToHwpx(request.markdown)) };
  } else if (request.operation === "fillForm") {
    const filled = await fillForm(toBuffer(request.buffer), request.values, request.outputFormat ?? "markdown");
    result = {
      format: filled.format,
      output: typeof filled.output === "string" ? filled.output : toBase64(filled.output),
      binary: typeof filled.output !== "string",
      fill: filled.fill,
    };
  } else if (request.operation === "compare") {
    result = await compare(toBuffer(request.left), toBuffer(request.right));
  } else {
    throw new Error(`Unsupported kordoc operation: ${request.operation}`);
  }
  process.stdout.write(JSON.stringify({ ok: true, result }));
} catch (error) {
  process.stdout.write(JSON.stringify({ ok: false, error: error instanceof Error ? error.message : String(error) }));
  process.exitCode = 1;
}
