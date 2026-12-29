import { existsSync, readFileSync, writeFileSync } from "node:fs";

const [resultsPath = "test-results/results.json", outputPath = "pr-comment.md"] =
  process.argv.slice(2);
const videoUrl = process.env.VIDEO_ARTIFACT_URL;
const reportUrl = process.env.REPORT_ARTIFACT_URL;
const runUrl = process.env.RUN_URL;

const ANSI = new RegExp(`${String.fromCharCode(27)}\\[[0-9;]*m`, "g");

function collectSpecs(suite, file = suite.file) {
  const own = (suite.specs ?? []).map((spec) => ({ ...spec, file: spec.file ?? file }));
  return own.concat((suite.suites ?? []).flatMap((child) => collectSpecs(child, child.file ?? file)));
}

function outcome(spec) {
  const results = spec.tests.flatMap((t) => t.results);
  const last = results.at(-1);
  return {
    status: last?.status ?? "skipped",
    duration: results.reduce((sum, r) => sum + r.duration, 0),
    error: last?.error?.message?.replace(ANSI, "").split("\n")[0],
  };
}

const ICON = { passed: "✅", failed: "❌", timedOut: "⏱️", skipped: "⏭️", interrupted: "⚠️" };

function render(report) {
  const specs = report.suites.flatMap((suite) => collectSpecs(suite));
  const rows = specs.map((spec) => {
    const { status, duration, error } = outcome(spec);
    const note = error ? `<br><sub>${error.replace(/\|/g, "\\|").slice(0, 200)}</sub>` : "";
    return `| ${ICON[status] ?? status} | \`${spec.file}\` | ${spec.title}${note} | ${(duration / 1000).toFixed(1)} s |`;
  });
  const { expected = 0, unexpected = 0, skipped = 0, flaky = 0 } = report.stats ?? {};
  const failed = unexpected > 0;
  const lines = [
    `## ${failed ? "❌" : "✅"} E2E testi (Playwright)`,
    "",
    `Uspešni: **${expected}**, neuspešni: **${unexpected}**, preskočeni: ${skipped}, nestabilni: ${flaky}.`,
    "",
    "| | Datoteka | Test | Čas |",
    "|---|---|---|---|",
    ...rows,
    "",
  ];
  if (failed && videoUrl) {
    lines.push(`🎥 **Videoposnetki neuspešnih testov:** [artefakt e2e-videos](${videoUrl})`, "");
  }
  if (reportUrl) lines.push(`📄 Poročilo HTML in sledi: [artefakt e2e-report](${reportUrl})`, "");
  if (runUrl) lines.push(`Zagon: ${runUrl}`);
  return lines.join("\n");
}

const body = existsSync(resultsPath)
  ? render(JSON.parse(readFileSync(resultsPath, "utf8")))
  : `## ❌ E2E testi (Playwright)\n\nTesti se niso zagnali (ni datoteke ${resultsPath}).${runUrl ? `\n\nZagon: ${runUrl}` : ""}`;

writeFileSync(outputPath, `${body}\n`);
console.log(body);
