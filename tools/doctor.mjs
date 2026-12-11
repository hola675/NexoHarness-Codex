import { existsSync, readFileSync, readdirSync, lstatSync, realpathSync, openSync, readSync, closeSync } from "node:fs";
import { createHash } from "node:crypto";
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
let deepDiagnostics = null;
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

const OWN_RUNTIME_FILES = new Set(["tools/context-output.py","tools/learning-ledger.py","tools/observability-collector.py","tools/control-center.py","tools/control-center.html","tools/control-review.py","tools/control-live.py","catalog/components.json","catalog/providers.json","plugins/nexo-harness/plugin.json",".github/workflows/vscode-pilot-checks.yml",".github/workflows/learning-addon-checks.yml",".github/workflows/global-addon-candidates.yml",".github/workflows/playwright-addon-checks.yml","config/optional-context-output.toml","config/optional-learning-mcp.toml","NexoHarness.cmd","tools/nexo-manager.py","tools/install-codex-global.py","tools/manage-own-mcp.py","tools/manage-observability-hook.py","tools/manage-recovery.py","tools/doctor-plus.py"]);
function managedPath(key, home, codex) {
  const prefix = "codex/nexo-harness/runtime/";
  if (key.startsWith(prefix) && OWN_RUNTIME_FILES.has(key.slice(prefix.length))) {
    return path.join(codex, ...key.split("/").slice(1));
  }
  if (key === "codex/AGENTS.md") return path.join(codex, "AGENTS.md");
  if (key === "codex/config.toml") return null; // Protected configuration is never read by Doctor.
  if (/^codex\/agents\/[a-z0-9][a-z0-9-]*\.toml$/.test(key)) {
    return path.join(codex, ...key.split("/").slice(1));
  }
  if (key === "home/.agents/vendor/agent-harness-skills/LICENSE") {
    return path.join(home, ".agents", "vendor", "agent-harness-skills", "LICENSE");
  }
  const parts = key.split("/");
  if (parts.length >= 5 && parts.slice(0, 3).join("/") === "home/.agents/skills" &&
      /^[a-z0-9][a-z0-9-]*$/.test(parts[3]) &&
      (parts.slice(4).join("/") === "SKILL.md" ||
       parts.length === 6 && parts[4] === "references" && /\.(md|json)$/.test(parts[5]))) {
    return path.join(home, ...parts.slice(1));
  }
  throw new Error("manifest contains an unrecognized managed path");
}

function pathEntryExists(file) {
  try {
    lstatSync(file);
    return true;
  } catch (error) {
    if (error.code === "ENOENT" || error.code === "ENOTDIR") return false;
    throw error;
  }
}

function readBoundedJson(file, maxBytes = 1024 * 1024) {
  const stat = localStat(file);
  if (!stat?.isFile() || stat.size > maxBytes) return null;
  return JSON.parse(readFileSync(file, "utf8"));
}

function sqliteHeader(file) {
  const stat = localStat(file);
  if (!stat?.isFile() || stat.size < 16) return "MISSING_OR_UNSAFE";
  let fd;
  try {
    fd = openSync(file, "r");
    const bytes = Buffer.alloc(16);
    if (readSync(fd, bytes, 0, bytes.length, 0) !== bytes.length) return "INVALID_HEADER";
    return bytes.toString("binary") === "SQLite format 3\0" ? "HEADER_VALID" : "INVALID_HEADER";
  } catch {
    return "UNREADABLE";
  } finally {
    if (fd !== undefined) closeSync(fd);
  }
}

function inspectMcpConfig(codex) {
  const file = path.join(codex, "config.toml");
  const stat = localStat(file);
  if (!stat?.isFile()) return { status: pathEntryExists(file) ? "UNKNOWN_UNSAFE_PATH" : "NOT_FOUND",
    mcpServerNames: [], syntaxValidated: false };
  if (stat.size > 1024 * 1024) return { status: "UNKNOWN_OVERSIZED", mcpServerNames: [], syntaxValidated: false };
  try {
    // Inventory table headers only. Never emit commands, args, env values or other TOML values.
    const source = readFileSync(file, "utf8");
    const names = [];
    for (const line of source.split(/\r?\n/)) {
      const match = line.match(/^\s*\[mcp_servers\.(?:"([^"]+)"|'([^']+)'|([A-Za-z0-9_-]+))\]\s*(?:#.*)?$/);
      const name = match?.[1] || match?.[2] || match?.[3];
      if (name) names.push(name);
    }
    const unique = [...new Set(names)].sort();
    return { status: "PARTIAL_STATIC", mcpServerNames: unique,
      duplicateNames: names.length - unique.length, syntaxValidated: false,
      limitation: "bounded TOML header scan only; values and effective runtime registration are not inspected" };
  } catch {
    return { status: "UNKNOWN_UNREADABLE", mcpServerNames: [], syntaxValidated: false };
  }
}

function inspectHooksAndAddons(codex) {
  const addonRoot = path.join(codex, "nexo-harness", "addons");
  const hooksPath = path.join(codex, "hooks.json");
  let hooks = { status: "NOT_FOUND", eventNames: [], postModelRequest: "UNKNOWN" };
  try {
    if (!localStat(hooksPath)?.isFile()) {
      if (pathEntryExists(hooksPath)) hooks = { status: "UNKNOWN_UNSAFE_PATH", eventNames: [], postModelRequest: "UNKNOWN" };
    } else {
      const record = readBoundedJson(hooksPath);
      if (!record || !record.hooks || typeof record.hooks !== "object" || Array.isArray(record.hooks)) {
        hooks = { status: "UNKNOWN_SCHEMA", eventNames: [], postModelRequest: "UNKNOWN" };
      } else {
        const post = record.hooks.PostModelRequest;
        const handlers = Array.isArray(post) ? post : post ? [post] : [];
        const referencesCollector = value => {
          if (typeof value === "string") return false;
          if (Array.isArray(value)) return value.some(referencesCollector);
          if (!value || typeof value !== "object") return false;
          return Object.entries(value).some(([key, child]) =>
            key === "command" && typeof child === "string" && child.toLowerCase().includes("observability-collector.py")
              ? true : referencesCollector(child));
        };
        hooks = { status: "READ_ONLY_STATIC", eventNames: Object.keys(record.hooks).sort(),
          postModelRequestHandlers: handlers.length, collectorHandlerRegistered: referencesCollector(handlers) };
      }
    }
  } catch {
    hooks = { status: "UNKNOWN_UNREADABLE", eventNames: [], postModelRequest: "UNKNOWN" };
  }

  const addons = {};
  for (const [id, dbName] of [["learning", "learning.sqlite3"], ["observability", "metrics.sqlite3"]]) {
    const root = path.join(addonRoot, id);
    let manifest = null;
    let settings = null;
    try { manifest = readBoundedJson(path.join(root, "installed.json")); } catch { /* report unknown below */ }
    if (id === "observability") {
      try { settings = readBoundedJson(path.join(root, "settings.json")); } catch { /* no values are emitted */ }
    }
    const database = path.join(root, dbName);
    addons[id] = { status: manifest ? "MANIFEST_PRESENT" : (pathEntryExists(root) ? "UNKNOWN" : "NOT_INSTALLED"),
      version: typeof manifest?.version === "string" ? manifest.version : null,
      schema: Number.isSafeInteger(manifest?.schema) ? manifest.schema : null,
      automaticCapture: typeof manifest?.automatic_capture === "boolean" ? manifest.automatic_capture : null,
      automaticAdoption: typeof manifest?.automatic_adoption === "boolean" ? manifest.automatic_adoption : null,
      enabled: typeof settings?.enabled === "boolean" ? settings.enabled : null,
      databaseHeader: sqliteHeader(database), databaseIntegrity: "NOT_CHECKED" };
  }

  const runtimeCollector = localStat(path.join(codex, "nexo-harness", "runtime", "tools", "observability-collector.py"))?.isFile() === true;
  const obsScript = runtimeCollector || ["observability-collector.py", "collector.py"]
    .some(name => localStat(path.join(addonRoot, "observability", name))?.isFile());
  const obs = addons.observability;
  // Compare only bounded known source files; presence and matching bytes are not runtime trust.
  const sourceMatches = (installed, source) => {
    try {
      const a = localStat(installed), b = localStat(source);
      if (!a?.isFile() || !b?.isFile() || a.size > 1024 * 1024 || b.size > 1024 * 1024) return "MISSING_OR_UNSAFE";
      const sha = p => createHash("sha256").update(readFileSync(p)).digest("hex");
      return sha(installed) === sha(source) ? "MATCHES_CURRENT_SOURCE" : "DIFFERS_FROM_CURRENT_SOURCE";
    } catch { return "UNKNOWN"; }
  };
  const ownedSources = {
    learning: ["learning/learning-ledger.py", "learning-ledger.py"],
    observability: ["observability/observability-collector.py", "observability-collector.py"],
    contextOutput: ["context-output/context-output.py", "context-output.py"],
  };
  const sourceComparisons = Object.fromEntries(Object.entries(ownedSources).map(([id, [dest, src]]) =>
    [id, sourceMatches(path.join(codex, "nexo-harness", "runtime", "tools", src), path.join(scriptDirectory, src))]));
  const mcpHeaders = inspectMcpConfig(codex);
  const ownMcpTables = Object.fromEntries(["nexo-context-output", "nexo-learning"].map(name =>
    [name, mcpHeaders.status === "PARTIAL_STATIC" ? (mcpHeaders.mcpServerNames.includes(name) ? "HEADER_PRESENT" : "HEADER_NOT_FOUND") : "UNKNOWN"]));
  const hookStatus = !hooks.collectorHandlerRegistered ? "NO_MANAGED_COLLECTOR_HANDLER_DETECTED"
    : !obsScript ? "HANDLER_REGISTERED_SOURCE_UNRESOLVED"
    : obs.enabled === false ? "HANDLER_REGISTERED_COLLECTOR_DISABLED"
    : obs.enabled === true ? "HANDLER_REGISTERED_NOT_RUNTIME_VERIFIED"
    : "HANDLER_REGISTERED_STATE_UNKNOWN";

  const codebaseRoot = path.join(addonRoot, "codebase-memory");
  let codebaseManifest = null;
  try { codebaseManifest = readBoundedJson(path.join(codebaseRoot, "installed.json")); } catch { /* summarize only */ }
  const codebaseBinary = localStat(path.join(codebaseRoot, "codebase-memory-mcp.exe"));
  addons["codebase-memory"] = { status: codebaseManifest ? "MANIFEST_PRESENT" : "NOT_INSTALLED",
    version: typeof codebaseManifest?.version === "string" ? codebaseManifest.version : null,
    binaryPresent: Boolean(codebaseBinary?.isFile()),
    binarySizeMatches: Boolean(codebaseBinary?.isFile() && codebaseBinary.size === codebaseManifest?.binary_bytes),
    recordedHashPresent: typeof codebaseManifest?.binary_sha256 === "string" && /^[a-f0-9]{64}$/.test(codebaseManifest.binary_sha256),
    binaryHashVerified: false,
    licensePresent: Boolean(localStat(path.join(codebaseRoot, "LICENSE"))?.isFile()) };

  const pluginCache = path.join(codex, "plugins", "cache");
  let duplicatePluginCandidates = [];
  try {
    if (localStat(pluginCache)?.isDirectory()) {
      duplicatePluginCandidates = readdirSync(pluginCache, { withFileTypes: true })
        .filter(entry => entry.isDirectory() && /nexo[-_]?harness/i.test(entry.name))
        .map(entry => entry.name).sort();
    }
  } catch { duplicatePluginCandidates = []; }

  return { configToml: mcpHeaders, hooks, ownMcpTables, sourceComparisons,
    observabilityHookStatus: hookStatus, addons, duplicatePluginCandidates,
    cacheRoot: { status: localStat(path.join(codex, "nexo-harness", "cache"))?.isDirectory() ? "PRESENT" : "ABSENT_OR_UNSAFE" },
    runtimeCertified: false,
    limitations: "Read-only metadata only; config TOML is header-scanned, hook commands are not emitted or executed, SQLite contents/integrity and executable authenticity are not verified. Bounded known add-on scripts compared with current source; MCP headers are not effective registration." };
}

function inspectManagedInstall() {
  const home = path.resolve(homedir());
  const codex = path.resolve(process.env.CODEX_HOME || path.join(home, ".codex"));
  const agents = path.join(home, ".agents");
  const repository = path.resolve(repositoryRoot);
  const state = path.join(codex, "nexo-harness");
  const manifestPath = path.join(state, "installed.json");
  const journalPath = path.join(state, "operation.lock");
  const within = (parent, child) => {
    const relative = path.relative(parent, child);
    return relative === "" || (!path.isAbsolute(relative) && relative !== ".." &&
      !relative.startsWith(`..${path.sep}`));
  };
  if ([home, codex].some(root => root === path.parse(root).root ||
      within(root, repository) || within(repository, root)) ||
      within(agents, codex) || within(codex, agents)) {
    return { status: "UNKNOWN", trackedFiles: 0, verifiedFiles: 0, driftedFiles: [],
      missingFiles: [], skippedProtectedFiles: 0, pendingJournal: false,
      limitation: "global roots overlap a protected or repository path" };
  }
  if (pathEntryExists(path.join(state, "mcp-config.lock"))) {
    return { status: "INTERRUPTED", trackedFiles: null, verifiedFiles: 0, driftedFiles: [],
      missingFiles: [], skippedProtectedFiles: 0, pendingJournal: true,
      limitation: "MCP configuration lock detected; manual reconciliation required; contents not read" };
  }
  const journal = localStat(journalPath);
  if (journal) {
    return { status: "INTERRUPTED", trackedFiles: null, verifiedFiles: 0, driftedFiles: [],
      missingFiles: [], skippedProtectedFiles: 0, pendingJournal: true,
      limitation: "pending journal detected by file presence only; contents were not read" };
  }
  if (pathEntryExists(journalPath)) {
    return { status: "UNKNOWN", trackedFiles: null, verifiedFiles: 0, driftedFiles: [],
      missingFiles: [], skippedProtectedFiles: 0, pendingJournal: "UNKNOWN",
      limitation: "journal path exists but is not a safe regular local file; contents were not read" };
  }
  const stat = localStat(manifestPath);
  if (!stat) {
    return { status: pathEntryExists(manifestPath) ? "UNKNOWN" : "NOT_MANAGED", trackedFiles: 0, verifiedFiles: 0, driftedFiles: [],
      missingFiles: [], skippedProtectedFiles: 0, pendingJournal: false,
      limitation: "managed installation manifest is absent or is not a safe regular local file" };
  }
  if (!stat.isFile() || stat.size > 1024 * 1024) {
    return { status: "UNKNOWN", trackedFiles: null, verifiedFiles: 0, driftedFiles: [],
      missingFiles: [], skippedProtectedFiles: 0, pendingJournal: false,
      limitation: "manifest is not a bounded regular file" };
  }
  try {
    const record = JSON.parse(readFileSync(manifestPath, "utf8"));
    if (record.schema !== 1 || typeof record.version !== "string" || !record.version.trim() ||
        !record.files || typeof record.files !== "object" || Array.isArray(record.files) ||
        Object.keys(record.files).length === 0) throw new Error("invalid manifest schema");
    const driftedFiles = [];
    const missingFiles = [];
    let verifiedFiles = 0;
    let skippedProtectedFiles = 0;
    for (const [key, expected] of Object.entries(record.files)) {
      if (typeof expected !== "string" || !/^[a-f0-9]{64}$/.test(expected)) {
        throw new Error("invalid manifest digest");
      }
      const file = managedPath(key, home, codex);
      if (file === null) {
        skippedProtectedFiles += 1;
        continue;
      }
      const fileStat = localStat(file);
      if (!fileStat || !fileStat.isFile()) {
        missingFiles.push(key);
        continue;
      }
      if (fileStat.size > 1024 * 1024) throw new Error("managed file exceeds inspection limit");
      const digest = createHash("sha256").update(readFileSync(file)).digest("hex");
      if (digest === expected) verifiedFiles += 1;
      else driftedFiles.push(key);
    }
    return { status: driftedFiles.length || missingFiles.length ? "DRIFT" : "CLEAN",
      version: record.version, trackedFiles: Object.keys(record.files).length, verifiedFiles,
      driftedFiles, missingFiles, skippedProtectedFiles, pendingJournal: false,
      limitation: "checks manifest-listed regular files only; config.toml is excluded and runtime is not certified" };
  } catch {
    return { status: "UNKNOWN", trackedFiles: null, verifiedFiles: 0, driftedFiles: [],
      missingFiles: [], skippedProtectedFiles: 0, pendingJournal: false,
      limitation: "manifest or managed file could not be safely validated" };
  }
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
  const runtimeInspection = inspectHooksAndAddons(codex);
  return {
    scope: "direct user and optional project-root skill folders; profile filenames only",
    userSkillCount: user.size, projectSkillCount: local.size,
    missingUserSkills: missing, missingProfileFiles: missingProfiles, duplicateCandidates: duplicates,
    projectInspected: Boolean(project), runtimeCertified: false,
    managedInstall: inspectManagedInstall(),
    runtimeInspection,
    runtimeBoundaries: { effectiveConfig: runtimeInspection.configToml.status,
      mcpDiscovery: "NOT_DISCOVERED", hooks: runtimeInspection.hooks.status,
      sqlite: "HEADER_ONLY", executables: "PRESENCE_METADATA_ONLY",
      runtime: "NOT_CERTIFIED" },
    limitations: "Inspects direct user and optional project skill folders, managed-file hashes, bounded MCP table headers, hook event names, and add-on metadata. Does not emit config values or hook commands, parse full TOML, discover or invoke MCPs, scan plugin caches beyond direct duplicate candidates, inspect SQLite contents, hash large executables, inspect admin/system scopes, nested folders, enabled skills or agent invocation. Linked/oversized files are not inspected."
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
    const integrity = globalDiscovery.managedInstall;
    const integrityStatus = integrity.status === "CLEAN" ? "PASS"
      : integrity.status === "DRIFT" || integrity.status === "INTERRUPTED" ? "WARN"
      : "PENDING";
    add(integrityStatus, "managed-install-integrity",
      `${integrity.status}; ${integrity.verifiedFiles} manifest-listed files verified; ${integrity.skippedProtectedFiles} protected files skipped. ${integrity.limitation}`);
    const runtime = globalDiscovery.runtimeInspection;
    add(runtime.configToml.status === "PARTIAL_STATIC" ? "PENDING" : "WARN", "global-config-toml",
      `${runtime.configToml.status}; ${runtime.configToml.mcpServerNames.length} MCP table name(s) recognized; full syntax and effective config are not verified.`);
    add(runtime.hooks.status === "READ_ONLY_STATIC" ? "PASS" : "PENDING", "managed-hook-registry",
      `${runtime.hooks.status}; ${runtime.hooks.eventNames.length} event type(s) recognized; handler values were not emitted or executed.`);
    add(runtime.observabilityHookStatus === "NO_MANAGED_COLLECTOR_HANDLER_DETECTED" ? "PASS" : "WARN",
      "observability-hook-linkage", runtime.observabilityHookStatus);
    for (const [id, status] of Object.entries(runtime.sourceComparisons)) {
      add(status === "MATCHES_CURRENT_SOURCE" ? "PENDING" : "WARN", `${id}-source-comparison`, `${status}; no runtime or ownership claim.`);
    }
    for (const [id, status] of Object.entries(runtime.ownMcpTables)) {
      add("PENDING", `${id}-mcp-table`, `${status}; effective registration and enabled state not checked.`);
    }
    for (const id of ["learning", "observability"]) {
      const addon = runtime.addons[id];
      add(addon.databaseHeader === "HEADER_VALID" ? "PENDING" : "WARN", `${id}-addon-static-integrity`,
        `version=${addon.version || "UNKNOWN"}; SQLite header=${addon.databaseHeader}; database content and integrity were not checked.`);
    }
    add(runtime.addons["codebase-memory"].binaryPresent && runtime.addons["codebase-memory"].binarySizeMatches
      ? "PENDING" : "WARN", "codebase-memory-artifact-metadata",
      `version=${runtime.addons["codebase-memory"].version || "UNKNOWN"}; binary presence/size checked; recorded hash not verified by Doctor.`);
    add(runtime.duplicatePluginCandidates.length ? "WARN" : "PASS", "duplicate-plugin-cache",
      `${runtime.duplicatePluginCandidates.length} direct cache candidate(s); plugin activation is not established.`);
  }

  const agentConfigPath = path.join(repositoryRoot, ".codex", "config.toml");
  if (!existsSync(agentConfigPath)) {
    add("FAIL", "project-agent-settings", ".codex/config.toml is missing");
  } else {
    const agentConfig = readFileSync(agentConfigPath, "utf8");
    const concurrency = agentConfig.match(/^max_concurrent_threads_per_session\s*=\s*(\d+)\s*$/m)?.[1];
    if (concurrency === "4") {
      add("PASS", "project-agent-settings", "source concurrency cap is 4 spawned threads plus lead; effective runtime not verified");
    } else {
      add("WARN", "project-agent-settings", "source concurrency cap must be 4; effective user settings not verified");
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

// Explicit local Python diagnostic; never execute a command from the inspected configuration.
const deep = process.argv.includes("--deep-global");
if (deep) {
  const i = process.argv.indexOf("--python");
  const executable = i >= 0 ? process.argv[i + 1] : null;
  if (!inspectGlobal || !executable || !path.isAbsolute(executable) || !localStat(executable)?.isFile()) {
    add("FAIL", "deep-global", "Requires --global-discovery and an explicit absolute Python executable.");
  } else {
    const args = ["-I", "-B", path.join(scriptDirectory, "doctor-plus.py")];
    if (process.argv.includes("--check-databases")) args.push("--check-databases");
    const probe = spawnSync(executable, args, {cwd: repositoryRoot, encoding: "utf8",
      timeout: 60_000, maxBuffer: 1024 * 1024, windowsHide: true, shell: false});
    try {
      if (probe.status !== 0) throw new Error("diagnostic unavailable");
      deepDiagnostics = JSON.parse(probe.stdout);
      if (deepDiagnostics.runtime_certified !== false || !Array.isArray(deepDiagnostics.checks)) throw new Error("invalid diagnostic");
      for (const row of deepDiagnostics.checks) {
        add(row.status === "CHECKED" ? "PASS" : "WARN", "deep-" + row.component,
          row.status + "; " + row.next_action);
      }
    } catch {
      deepDiagnostics = null;
      add("WARN", "deep-global", "Local diagnostic unavailable or timed out; raw output suppressed.");
    }
  }
}

const failed = results.some((result) => result.status === "FAIL");
const incomplete = results.some((result) => result.status === "WARN" || result.status === "PENDING");
if (jsonOutput) {
  console.log(JSON.stringify({ status: failed ? "FAIL" : incomplete ? "INCOMPLETE" : "PASS",
    scope: inspectGlobal ? "repository and explicit read-only user-global inspection" : "repository checks only",
    staticOnly, runtimeCertified: false, skillMetadata, globalDiscovery, deepDiagnostics, results }, null, 2));
} else {
  for (const result of results) {
    console.log(`${result.status.padEnd(7)} ${result.check}: ${result.detail}`);
  }
}

if (failed) process.exitCode = 1;
