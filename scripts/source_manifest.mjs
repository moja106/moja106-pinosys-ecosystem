#!/usr/bin/env node
import { createHash } from "node:crypto";
import { readFileSync, statSync, mkdirSync, writeFileSync } from "node:fs";
import { dirname, resolve, relative } from "node:path";
import { fileURLToPath } from "node:url";
import { spawnSync } from "node:child_process";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
const command = args[0];
function option(name, fallback) {
  const index = args.indexOf(name);
  return index >= 0 && args[index + 1] ? args[index + 1] : fallback;
}
function git(...parts) {
  const result = spawnSync("git", parts, { cwd: root, encoding: "utf8" });
  if (result.status !== 0) throw new Error(result.stderr || `git ${parts.join(" ")} failed`);
  return result.stdout.trim();
}
function sha256(bytes) {
  return createHash("sha256").update(bytes).digest("hex");
}
function sortedObject(value = {}) {
  return Object.fromEntries(Object.entries(value).sort(([a], [b]) => a.localeCompare(b)));
}
function buildManifest(sourceCommit, sourceBranch, outputPath) {
  const packagePath = resolve(root, "package.json");
  const requirementsPath = resolve(root, "backend/requirements.txt");
  const packageJson = JSON.parse(readFileSync(packagePath, "utf8"));
  const requirements = readFileSync(requirementsPath, "utf8")
    .split(/\r?\n/)
    .map(line => line.trim())
    .filter(line => line && !line.startsWith("#"));
  const outputRelative = relative(root, resolve(outputPath)).replaceAll("\\", "/");
  const paths = git("ls-files", "-z").split("\0").filter(Boolean)
    .map(path => path.replaceAll("\\", "/"))
    .filter(path => path !== outputRelative)
    .sort((a, b) => a.localeCompare(b));
  const files = paths.map(path => {
    const absolute = resolve(root, path);
    const bytes = readFileSync(absolute);
    return { path, size_bytes: statSync(absolute).size, sha256: sha256(bytes) };
  });
  return {
    schema_version: "1.0.0",
    artifact_id: "PINOSYS-SOURCE-CORPUS",
    artifact_version: packageJson.version || "0.0.0",
    product: "PinoSys R&D Ecosystem",
    repository: process.env.GITHUB_REPOSITORY || "moja106/moja106-pinosys-ecosystem",
    source_commit: sourceCommit,
    source_branch: sourceBranch,
    generated_by: "scripts/source_manifest.mjs",
    file_count: files.length,
    total_size_bytes: files.reduce((total, file) => total + file.size_bytes, 0),
    dependencies: {
      frontend: {
        package_name: packageJson.name || null,
        package_version: packageJson.version || null,
        dependencies: sortedObject(packageJson.dependencies),
        dev_dependencies: sortedObject(packageJson.devDependencies),
        lockfile: "package-lock.json"
      },
      backend: {
        requirements_file: "backend/requirements.txt",
        requirements
      }
    },
    files
  };
}
function usage() {
  console.error("Usage: node scripts/source_manifest.mjs generate --output <path> | verify --manifest <path>");
  process.exit(2);
}
if (!["generate", "verify"].includes(command)) usage();

if (command === "generate") {
  const output = resolve(root, option("--output", "artifacts/pinosys-source-manifest.json"));
  const sourceCommit = process.env.PINOSYS_SOURCE_COMMIT || git("rev-parse", "HEAD");
  const sourceBranch = process.env.PINOSYS_SOURCE_BRANCH || process.env.GITHUB_HEAD_REF ||
    process.env.GITHUB_REF_NAME || git("branch", "--show-current");
  const manifest = buildManifest(sourceCommit, sourceBranch, output);
  mkdirSync(dirname(output), { recursive: true });
  writeFileSync(output, JSON.stringify(manifest, null, 2) + "\n");
  console.log(`Generated ${manifest.file_count} file hashes (${manifest.total_size_bytes} bytes) for ${sourceCommit}`);
} else {
  const manifestPath = resolve(root, option("--manifest", "artifacts/pinosys-source-manifest.json"));
  const actual = JSON.parse(readFileSync(manifestPath, "utf8"));
  const expected = buildManifest(actual.source_commit, actual.source_branch, manifestPath);
  if (JSON.stringify(actual) !== JSON.stringify(expected)) {
    console.error("Manifest verification failed: tracked files or dependency inventory differ.");
    process.exit(1);
  }
  console.log(`Verified ${expected.file_count} file hashes for ${expected.source_commit}`);
}
