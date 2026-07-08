// Shared agent-contract schema: versioned validation + migration.
// Ported verbatim (data-in/data-out only) from the design handoff's portable
// contract-schema.js into an ES module. No DOM dependencies.

export const CURRENT_VERSION = 1;

// Field rules for the current (v1) contract shape.
// Returns an array of bare messages; callers prefix with "Contract N: " / "Row N: ".
export function validate(c) {
  const errs = [];
  if (typeof c !== "object" || c === null || Array.isArray(c)) {
    errs.push("must be a JSON object");
    return errs;
  }
  if (typeof c.name !== "string" || c.name.trim() === "")
    errs.push("name must be a non-empty string");
  if (typeof c.description !== "string" || c.description.trim() === "")
    errs.push("description must be a non-empty string");
  if (typeof c.latency_ms !== "number" || !isFinite(c.latency_ms) || c.latency_ms <= 0)
    errs.push("latency_ms must be a number greater than 0");
  if (typeof c.ucr !== "number" || !isFinite(c.ucr) || c.ucr < 0 || c.ucr > 1)
    errs.push("ucr must be a number between 0 and 1");
  return errs;
}

// One entry per source version, upgrading a contract exactly one step.
const MIGRATIONS = {};

// Upgrade a single already-valid contract to CURRENT_VERSION.
export function migrate(c, fromVersion) {
  let v = fromVersion || 1;
  let out = { name: c.name, description: c.description, latency_ms: c.latency_ms, ucr: c.ucr };
  while (v < CURRENT_VERSION) {
    if (!MIGRATIONS[v]) break;
    out = MIGRATIONS[v](out);
    v = v + 1;
  }
  return out;
}

// Accepts a bare contract object, a bare array, or {schema_version, contracts:[…]}.
export function parseAny(value) {
  let fromVersion = 1;
  let list;
  const isWrapper =
    typeof value === "object" &&
    value !== null &&
    !Array.isArray(value) &&
    Object.prototype.hasOwnProperty.call(value, "schema_version");
  if (isWrapper) {
    const sv = value.schema_version;
    if (typeof sv !== "number" || !isFinite(sv) || sv !== Math.floor(sv) || sv < 1) {
      return { ok: false, contracts: [], errors: ["schema_version must be a positive integer"], fromVersion: null, migrated: false };
    }
    if (sv > CURRENT_VERSION) {
      return { ok: false, contracts: [], errors: ["schema_version " + sv + " is not supported; latest supported is " + CURRENT_VERSION], fromVersion: sv, migrated: false };
    }
    if (!Array.isArray(value.contracts)) {
      return { ok: false, contracts: [], errors: ["A schema_version wrapper must contain a contracts array"], fromVersion: sv, migrated: false };
    }
    fromVersion = sv;
    list = value.contracts;
  } else {
    list = Array.isArray(value) ? value : [value];
  }
  if (list.length === 0) {
    return { ok: false, contracts: [], errors: ["The imported array contains no contracts."], fromVersion, migrated: false };
  }
  const errors = [];
  for (let i = 0; i < list.length; i++) {
    const errs = validate(list[i]);
    for (let j = 0; j < errs.length; j++) errors.push("Contract " + (i + 1) + ": " + errs[j]);
  }
  if (errors.length > 0) {
    return { ok: false, contracts: [], errors, fromVersion, migrated: false };
  }
  const contracts = [];
  for (let k = 0; k < list.length; k++) contracts.push(migrate(list[k], fromVersion));
  return { ok: true, contracts, errors: [], fromVersion, migrated: fromVersion < CURRENT_VERSION };
}
