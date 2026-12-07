import { spawnSync } from "node:child_process";
import { readFileSync } from "node:fs";
import path from "node:path";

const root = process.env.CLAUDE_PROJECT_DIR ?? process.cwd();

function readInput() {
  try {
    return JSON.parse(readFileSync(0, "utf8"));
  } catch {
    return {};
  }
}

function run(command, args, cwd) {
  const result = spawnSync(command, args, { cwd, encoding: "utf8" });
  return { code: result.status ?? 1, output: `${result.stdout ?? ""}${result.stderr ?? ""}`.trim() };
}

const input = readInput();
const filePath = input.tool_input?.file_path;
if (!filePath) process.exit(0);

const absolute = path.resolve(root, filePath);
const relative = path.relative(root, absolute).split(path.sep).join("/");
const backend = path.join(root, "backend");
const frontend = path.join(root, "frontend");
const problems = [];

if (relative.startsWith("backend/") && relative.endsWith(".py")) {
  const target = path.relative(backend, absolute);
  run("uv", ["run", "ruff", "format", target], backend);
  const check = run("uv", ["run", "ruff", "check", "--fix", target], backend);
  if (check.code !== 0) problems.push(check.output);
}

if (relative.startsWith("frontend/src/") && /\.(ts|tsx|mts)$/.test(relative)) {
  const target = path.relative(frontend, absolute);
  const eslint = path.join(frontend, "node_modules", "eslint", "bin", "eslint.js");
  const lint = run(process.execPath, [eslint, "--fix", "--max-warnings=0", target], frontend);
  if (lint.code !== 0) problems.push(lint.output);
}

if (problems.length > 0) {
  process.stderr.write(`Linter je našel napake v ${relative}:\n${problems.join("\n")}\n`);
  process.exit(2);
}
