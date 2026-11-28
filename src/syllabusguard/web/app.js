const $ = (id) => document.getElementById(id);
let report;
const modes = document.querySelectorAll('input[name="mode"]');
function updateMode() {
  const fileMode = document.querySelector('input[name="mode"]:checked').value === "files";
  $("text-inputs").hidden = fileMode;
  $("file-inputs").hidden = !fileMode;
  for (const id of ["topics", "material"]) $(id).required = !fileMode;
  for (const id of ["syllabus-file", "material-file"]) $(id).required = fileMode;
}
modes.forEach((input) => input.addEventListener("change", updateMode));
$("example").addEventListener("click", () => {
  modes[0].checked = true;
  updateMode();
  $("topics").value = "Photosynthesis\nCell division\nCellular respiration";
  $("material").value = "Photosynthesis converts light energy into chemical energy in plants.\nप्रकाश संश्लेषण पौधों में होता है।\nകോശശ്വസനം releases energy from nutrients.";
  $("topics").focus();
});
function element(tag, content, className) {
  const node = document.createElement(tag);
  if (content) node.textContent = content;
  if (className) node.className = className;
  return node;
}
function render(data) {
  $("empty").hidden = true;
  $("results").hidden = false;
  $("score").textContent = data.coverage_percent + "%";
  $("progress").value = data.coverage_percent;
  $("counts").textContent = data.topics.filter(t => t.status === "covered").length + " of " + data.topics.length + " topics covered";
  $("topic-results").replaceChildren();
  for (const topic of data.topics) {
    const row = element("article", "", "topic-result");
    const heading = element("div", "", "topic-heading");
    heading.append(element("h3", topic.title), element("span", topic.status, "badge " + topic.status));
    row.append(heading);
    if (topic.evidence) row.append(element("blockquote", topic.evidence.excerpt));
    else row.append(element("p", "Add notes or review this topic next."));
    if (topic.unmet_prerequisites.length) {
      row.append(element("p", "Review prerequisites: " + topic.unmet_prerequisites.join(", ")));
    }
    for (const ref of topic.references) {
      const link = element("a", "Read: " + ref.title + " ↗");
      const url = new URL(ref.url);
      if (url.protocol !== "https:") continue;
      link.href = url.href;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      row.append(link);
    }
    $("topic-results").append(row);
  }
  $("status").textContent = "Analysis complete. " + data.coverage_percent + "% weighted coverage.";
}
$("analysis-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  $("error").hidden = true;
  $("submit").disabled = true;
  $("status").textContent = "Checking your notes…";
  // Clear stale results, so a failed request cannot be mistaken for the new analysis.
  $("results").hidden = true;
  $("empty").hidden = false;
  report = undefined;
  try {
    const fileMode = document.querySelector('input[name="mode"]:checked').value === "files";
    let body, headers = {}, endpoint = "/api/v1/analyze";
    if (fileMode) {
      body = new FormData();
      for (const key of ["syllabus", "material"]) {
        const file = $(key + "-file").files[0];
        if (!file || file.size > 5 * 1024 * 1024) throw new Error("Choose two files of at most 5 MiB each.");
        body.append(key, file);
      }
      endpoint += "/files";
    } else {
      const titles = $("topics").value.split(/\r?\n/).map(x => x.trim()).filter(Boolean);
      if (!titles.length || titles.length > 100 || titles.some(x => x.length > 200)) {
        throw new Error("Use 1–100 topics, each at most 200 characters.");
      }
      body = JSON.stringify({syllabus: {topics: titles.map((title, i) => ({id: "topic-" + (i + 1), title}))}, material: $("material").value});
      headers = {"Content-Type": "application/json"};
    }
    const response = await fetch(endpoint, {method: "POST", headers, body, signal: AbortSignal.timeout(60000)});
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "Please check your input and try again.");
    report = data;
    render(data);
  } catch (error) {
    $("error").textContent = error.name === "TimeoutError" ? "The check timed out. Try a smaller document." : error.message;
    $("error").hidden = false;
    $("status").textContent = "Analysis failed. Check the error message.";
  } finally {
    $("submit").disabled = false;
  }
});
$("download").addEventListener("click", () => {
  if (!report) return;
  const url = URL.createObjectURL(new Blob([JSON.stringify(report, null, 2)], {type: "application/json"}));
  const link = element("a");
  link.href = url;
  link.download = "syllabusguard-report.json";
  link.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
});
