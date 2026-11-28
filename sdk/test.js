import {test} from "node:test";
import assert from "node:assert/strict";
import {SyllabusGuard, SyllabusGuardError} from "./index.js";

test("JSON request and AbortSignal are forwarded", async () => {
  const signal = new AbortController().signal;
  const client = new SyllabusGuard("https://example.test/", {fetch: async (url, options) => {
    assert.equal(url, "https://example.test/api/v1/analyze");
    assert.deepEqual(JSON.parse(options.body), {syllabus: {topics: []}, material: "notes"});
    assert.equal(options.signal, signal);
    return Response.json({coverage_percent: 50});
  }});
  assert.equal((await client.analyze({topics: []}, "notes", {signal})).coverage_percent, 50);
});
test("multipart sends filenames without manual Content-Type", async () => {
  const client = new SyllabusGuard("http://localhost:8000", {fetch: async (_, options) => {
    assert.equal(options.body.get("syllabus").name, "syllabus.json");
    assert.equal(options.body.get("material").name, "notes.md");
    assert.equal(options.headers, undefined);
    return Response.json({topics: []});
  }});
  await client.analyzeFiles(new Blob(["{}"]), new Blob(["notes"]), {materialName: "notes.md"});
});
test("HTTP errors preserve status", async () => {
  const client = new SyllabusGuard(undefined, {fetch: async () => Response.json({detail: "Invalid"}, {status: 422})});
  await assert.rejects(client.analyze({}, ""), error => error instanceof SyllabusGuardError && error.status === 422);
});
test("non-JSON response is actionable", async () => {
  const client = new SyllabusGuard(undefined, {fetch: async () => new Response("bad gateway", {status: 502})});
  await assert.rejects(client.analyze({}, ""), /invalid JSON/);
});
test("rejects unsafe base URLs", () => {
  for (const url of ["file:///tmp/test", "https://user:pass@example.test", "https://example.test/?key=secret"]) {
    assert.throws(() => new SyllabusGuard(url), TypeError);
  }
});
test("live API integration when enabled", {skip: !process.env.SYLLABUSGUARD_TEST_URL}, async () => {
  const client = new SyllabusGuard(process.env.SYLLABUSGUARD_TEST_URL);
  const syllabus = {topics: [{id: "p", title: "Photosynthesis"}]};
  assert.equal((await client.analyze(syllabus, "प्रकाश संश्लेषण")).coverage_percent, 100);
  assert.equal((await client.analyzeFiles(
    new Blob([JSON.stringify(syllabus)]), new Blob(["Photosynthesis"])
  )).coverage_percent, 100);
});
