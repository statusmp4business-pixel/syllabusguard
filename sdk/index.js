/** Fetch-based client for browsers and Node 20+. No runtime dependencies. */
export class SyllabusGuardError extends Error {
  constructor(message, status) {
    super(message);
    this.name = "SyllabusGuardError";
    this.status = status;
  }
}
export class SyllabusGuard {
  constructor(baseUrl = "http://127.0.0.1:8000", {fetch: fetchImpl = globalThis.fetch} = {}) {
    const url = new URL(baseUrl);
    if (!["http:", "https:"].includes(url.protocol) || url.username || url.password || url.search || url.hash) {
      throw new TypeError("Use an HTTP(S) base URL without credentials, query or fragment");
    }
    this.baseUrl = url.href.replace(/\/$/, "");
    this.fetch = fetchImpl;
  }
  async request(path, options) {
    const response = await this.fetch(this.baseUrl + path, options);
    let data;
    try {
      data = await response.json();
    } catch {
      throw new SyllabusGuardError("Server returned invalid JSON", response.status);
    }
    if (!response.ok) {
      throw new SyllabusGuardError(
        typeof data.detail === "string" ? data.detail : "SyllabusGuard request failed",
        response.status
      );
    }
    return data;
  }
  analyze(syllabus, material, {signal} = {}) {
    return this.request("/api/v1/analyze", {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({syllabus, material}), signal
    });
  }
  analyzeFiles(syllabus, material, {signal, syllabusName = "syllabus.json", materialName = "material.txt"} = {}) {
    const body = new FormData();
    body.append("syllabus", syllabus, syllabus.name || syllabusName);
    body.append("material", material, material.name || materialName);
    return this.request("/api/v1/analyze/files", {method: "POST", body, signal});
  }
}
