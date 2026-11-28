# SyllabusGuard JavaScript SDK v0.1.0

A zero-runtime-dependency ES module using Fetch, FormData and Blob. Requires a
modern browser or Node 20+. Import `sdk/index.js` directly from a checkout;
the npm package is prepared but publication is not claimed.

```javascript
import { SyllabusGuard, SyllabusGuardError } from "./index.js";
const client = new SyllabusGuard("http://127.0.0.1:8000");
const controller = new AbortController();
try {
  const report = await client.analyze(
    { topics: [{ id: "p", title: "Photosynthesis" }] },
    "പ്രകാശസംശ്ലേഷണം",
    { signal: controller.signal }
  );
  console.log(report.coverage_percent);
} catch (error) {
  if (error instanceof SyllabusGuardError) console.error(error.status, error.message);
  else throw error; // Network failures and cancellation use the Fetch errors.
}
```

For files, call `analyzeFiles(syllabusBlob, materialBlob, options)`. Browser File
objects retain their filenames. Blob defaults are syllabus.json and material.txt;
override `syllabusName` / `materialName` when passing other formats.
Options also accept `signal`. Do not manually set the multipart Content-Type.

The constructor's optional second argument accepts `{ fetch: customFetch }` for
testing or authenticated gateway integration. HTTP errors carry a `status`;
invalid JSON responses also throw `SyllabusGuardError`. No automatic retries
or timeout are imposed; use AbortController/AbortSignal.

The API is same-origin by default. Cross-origin browsers need an explicit CORS
gateway policy. Node is not subject to browser CORS.

Run `npm test --prefix sdk`; set `SYLLABUSGUARD_TEST_URL` to include live API
tests. `npm pack ./sdk` prepares a distributable tarball. Package and registry
ownership must be configured separately before publishing.
