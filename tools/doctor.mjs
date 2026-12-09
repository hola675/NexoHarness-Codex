import { existsSync, readFileSync, readdirSync, lstatSync, realpathSync } from "node:fs";
import { homedir } from "node:os";
import path from "node:path";
import { spawnSync } from "node:child_process";
import { fileURLToPath } from "node:url";

const scriptDirectory = path.dirname(fileURLToPath(import.meta.url));
const repositoryRoot = path.resolve(scriptDirectory, "..");
const jsonOutput = process.argv.includes("--json");
const staticOnly = process.argv.includes("--static");
let skillMetadata = null;
let globalDiscovery = null;
const inspectGlobal = process.argv.includes("--global-discovery");
const results = [];

function add(status, check, detail) {
  results.push({ status, check, detail });
}

function readJson(relativePath) {
  return JSON.parse(readFileSync(path.join(repositoryRoot, relativePath), "utf8"));
}


function localStat(file) {
  try {
    const stat = lstatSync(file);
    if (stat.isSymbolicLink()) return null;
    // Do not follow a linked ancestor for this optional inventory.
    if (path.relative(path.resolve(file), realpathSync(file)) !== "") return null;
    return stat;
  } catch (error) {
    if (error.code === "ENOENT" || error.code === "ENOTDIR") return null;
    throw error;
  }
}

function scanSkills(root, wanted) {
  const found = new Map();
  if (!localStat(root)?.isDirectory()) return found;
  for (const entry of readdirSync(root, { withFileTypes: true })) {
    if (!entry.isDirectory() || entry.isSymbolicLink()) continue;
    const file = path.join(root, entry.name, "SKILL.md");
    const stat = localStat(file);
    if (!stat?.isFile() || stat.size > 64 * 1024) continue;
    const header = readFileSync(file, "utf8").match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1];
    const name = header?.match(/^name:[ \t]*["']?([a-z0-9][a-z0-9-]*)["']?[ \t]*\r?$/m)?.[1];
    if (name && wanted.has(name)) found.set(name, (found.get(name) || 0) + 1);
  }
  return found;
}

function inspectUserCatalog(skills, agents) {
  const home = homedir();
  const codex = path.resolve(process.env.CODEX_HOME || path.join(home, ".codex"));
  const projectIndex = process.argv.indexOf("--project-root");
  const project = projectIndex < 0 ? null : process.argv[projectIndex + 1];
  if (projectIndex >= 0 && (!project || project.startsWith("--") || !path.isAbsolute(project))) {
    throw new Error("--project-root requires an absolute project directory");
  }
  if (project && !localStat(project)?.isDirectory()) {
    throw new Error("--project-root is not an ordinary directory");
  }
  const wanted = new Set(skills.map(s => s.id));
  const userRoot = path.join(home, ".agents", "skills");
  const projectRoot = project && path.join(project, ".agents", "skills");
  const user = scanSkills(userRoot, wanted);
  const local = projectRoot && path.relative(userRoot, projectRoot) !== ""
    ? scanSkills(projectRoot, wanted) : new Map();
  const missing = [...wanted].filter(id => !user.has(id)).sort();
  const duplicates = [...wanted].filter(id => (user.get(id) || 0) + (local.get(id) || 0) > 1).sort();
  const missingProfiles = agents.map(a => a.id).filter(id =>
    !localStat(path.join(codex, "agents", id + ".toml"))?.isFile()).sort();
  return {
    scope: "direct user and optional project-root skill folders; profile filenames only",
    userSkillCount: user.size, projectSkillCount: local.size,
    missingUserSkills: missing, missingProfileFiles: missingProfiles, duplicateCandidates: duplicates,
    projectInspected: Boolean(project), runtimeCertified: false,
    limitations: "Does not inspect plugin caches, admin/system scopes, nested folders, effective config, enabled skills or agent invocation. Linked/oversized files are not inspected."
  };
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
  let descriptionBytes = 0;
  let descriptionCharacters = 0;
  const descriptionLengths = [];
  for (const skill of skills) {
    const source = readFileSync(path.join(repositoryRoot, skill.destination), "utf8");
    const header = source.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1];
    const description = header?.match(/^description:[ \t]*(.+)\r?$/m)?.[1]?.trim();
    if (!description) throw new Error(`missing description: ${skill.id}`);
    const value = [skill.id, skill.destination, description].join("\n") + "\n";
    descriptionBytes += Buffer.byteLength(description, "utf8");
    const length = [...description].length;
    descriptionCharacters += length;
    descriptionLengths.push({ id: skill.id, characters: length });
    metadataBytes += Buffer.byteLength(value, "utf8");
    metadataCharacters += [...value].length;
  }
  const instructions = readFileSync(path.join(repositoryRoot, "templates/vscode/AGENTS.md"), "utf8");
  descriptionLengths.sort((a, b) => b.characters - a.characters || a.id.localeCompare(b.id));
  skillMetadata = { count: skills.length, sourceBytes: metadataBytes,
    sourceCharacters: metadataCharacters, scope: "cataloged source metadata only",
    descriptionBytes, descriptionCharacters, longestDescriptions: descriptionLengths.slice(0, 5),
    globalInstructionCharacters: [...instructions].length,
    globalInstructionBytes: Buffer.byteLength(instructions, "utf8"),
    runtimeTokens: null };
  add("PASS", "skill-metadata", `${skills.length} descriptions; ${metadataBytes} UTF-8 bytes of source name/path/description. Not runtime tokens or effective discovery.`);

  if (inspectGlobal) {
    globalDiscovery = inspectUserCatalog(skills, agents);
    const issues = globalDiscovery.missingUserSkills.length + globalDiscovery.missingProfileFiles.length +
      globalDiscovery.duplicateCandidates.length;
    add(issues ? "WARN" : "PASS", "global-file-discovery",
      `${globalDiscovery.userSkillCount} cataloged user skills; ${globalDiscovery.duplicateCandidates.length} duplicate candidates. Not effective runtime discovery.`);
  }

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
add("N/A", "desktop-runtime", "outside the supported target scope; not certified");
add("PENDING", "effective-skill-catalog", "source catalog does not establish visible or enabled skills, duplicates, truncation or model usage");

const failed = results.some((result) => result.status === "FAIL");
if (jsonOutput) {
  console.log(JSON.stringify({ status: failed ? "FAIL" : "PASS", scope: "repository checks only", staticOnly, runtimeCertified: false, skillMetadata, globalDiscovery, results }, null, 2));
} else {
  for (const result of results) {
    console.log(`${result.status.padEnd(7)} ${result.check}: ${result.detail}`);
  }
}

if (failed) process.exitCode = 1;
