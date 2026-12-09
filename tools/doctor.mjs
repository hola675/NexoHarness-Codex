import { existsSync, readFileSync } from "node:fs";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
const repositoryRoot = path.resolve(scriptDirectory, "..");
const jsonOutput = process.argv.includes("--json");
const staticOnly = process.argv.includes("--static");
let skillMetadata = null;
const results = [];

function add(status, check, detail) {
  results.push({ status, check, detail });
}

function readJson(relativePath) {
  return JSON.parse(readFileSync(path.join(repositoryRoot, relativePath), "utf8"));
}

const validation = spawnSync(process.execPath, [path.join(scriptDirectory, "validate-catalog.mjs")], {
  cwd: repositoryRoot,
  encoding: "utf8",
  timeout: 10_000,
  windowsHide: true,
});
if (validation.status === 0) {
  add("PASS", "catalog", validation.stdout.trim());
} else {
  add("FAIL", "catalog", (validation.stderr || validation.stdout || validation.error?.message || "validation failed").trim());
}

const providerValidation = spawnSync(process.execPath, [path.join(scriptDirectory, "validate-providers.mjs")], {
  cwd: repositoryRoot,
  encoding: "utf8",
  timeout: 10_000,
  windowsHide: true,
});
if (providerValidation.status === 0) {
  add("PASS", "provider-registry", providerValidation.stdout.trim());
} else {
  add("FAIL", "provider-registry", (providerValidation.stderr || providerValidation.stdout || providerValidation.error?.message || "provider validation failed").trim());
}

try {
  const marketplace = readJson(".agents/plugins/marketplace.json");
  const plugin = readJson("plugins/nexo-harness/plugin.json");
  const entry = marketplace.plugins?.find((candidate) => candidate.name === plugin.name);
  if (entry) {
    add("PASS", "local-marketplace", `${marketplace.name} exposes ${plugin.name}`);
  } else {
    add("FAIL", "local-marketplace", "plugin manifest is not listed in the repository marketplace");
  }
} catch (error) {
  add("FAIL", "local-marketplace", error.message);
}

try {
  const catalog = readJson("catalog/components.json");
  const skills = catalog.components.filter((component) => component.kind === "skill");
  const agents = catalog.components.filter((component) => component.kind === "agent");
  add("PASS", "packaged-capabilities", `${skills.length} skills and ${agents.length} project agents cataloged`);
  // Source metadata only. Codex adds formatting, installed paths and other skills.
  let metadataBytes = 0;
  let metadataCharacters = 0;
  for (const skill of skills) {
    const source = readFileSync(path.join(repositoryRoot, skill.destination), "utf8");
    const header = source.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1];
    const description = header?.match(/^description:[ \t]*(.+)\r?$/m)?.[1]?.trim();
    if (!description) throw new Error(`missing description: ${skill.id}`);
    const value = [skill.id, skill.destination, description].join("\n") + "\n";
    metadataBytes += Buffer.byteLength(value, "utf8");
    metadataCharacters += [...value].length;
  }
  skillMetadata = { count: skills.length, sourceBytes: metadataBytes,
    sourceCharacters: metadataCharacters, scope: "cataloged source metadata only",
    runtimeTokens: null };
  add("PASS", "skill-metadata", `${skills.length} descriptions; ${metadataBytes} UTF-8 bytes of source name/path/description. Not runtime tokens or effective discovery.`);

  const agentConfigPath = path.join(repositoryRoot, ".codex", "config.toml");
  if (!existsSync(agentConfigPath)) {
    add("FAIL", "project-agent-settings", ".codex/config.toml is missing");
  } else {
    const agentConfig = readFileSync(agentConfigPath, "utf8");
    const concurrency = agentConfig.match(/^max_concurrent_threads_per_session\s*=\s*(\d+)\s*$/m)?.[1];
    if (concurrency) {
      add("PASS", "project-agent-settings", `project concurrency cap is ${concurrency}`);
    } else {
      add("WARN", "project-agent-settings", "no concurrency cap was found");
    }
  }
} catch (error) {
  add("FAIL", "packaged-capabilities", error.message);
}

if (staticOnly) {
  add("PENDING", "codex-cli-version", "version probe skipped in static mode");
} else {
const codexVersion = spawnSync("codex", ["--version"], {
  cwd: repositoryRoot,
  encoding: "utf8",
  timeout: 5_000,
  windowsHide: true,
});
if (!codexVersion.error && codexVersion.status === 0) {
  add("PASS", "codex-cli-version", codexVersion.stdout.trim());
} else {
  add("WARN", "codex-cli-version", "CLI executable probe failed; verify codex --version in the actual shell. IDE and desktop may use a bundled runtime.");
}

}
add("PENDING", "cli-runtime", "verify effective config, discovery and execution in the actual CLI");
add("PENDING", "ide-runtime", "verify extension version, discovery, delegation and session continuity in VS Code");
add("PENDING", "desktop-runtime", "verify local project, discovery, worktree isolation and optional visual capabilities in desktop");
add("PENDING", "effective-skill-catalog", "source catalog does not establish visible or enabled skills, duplicates, truncation or model usage");

const failed = results.some((result) => result.status === "FAIL");
if (jsonOutput) {
  console.log(JSON.stringify({ status: failed ? "FAIL" : "PASS", scope: "repository checks only", staticOnly, runtimeCertified: false, skillMetadata, results }, null, 2));
} else {
  for (const result of results) {
    console.log(`${result.status.padEnd(7)} ${result.check}: ${result.detail}`);
  }
}

if (failed) process.exitCode = 1;
