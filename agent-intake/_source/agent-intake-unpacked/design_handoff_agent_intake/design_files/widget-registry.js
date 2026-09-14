// Widget registry for the Widget Explorer: one entry per registered widget.
// This file is the single source of truth for the dropdown, gallery, and docs panel.
window.WidgetRegistry = [
  {
    id: "ContractManualEntry",
    label: "Contract manual entry",
    desc: "Form for defining one agent contract, with archetype templates, live SLA figures, and an edit mode.",
    hint: "100%,560px",
    usage: "Mount in step 4 (or anywhere contracts are defined). Bare mount adds contracts via onadd; pass initial to switch to edit mode, where onsave and oncancel replace onadd. Changing resetkey re-seeds the fields from initial.",
    props: [
      { name: "onadd", type: "function", desc: "Called in add mode with the validated contract {name, description, latency_ms, ucr}; fields clear after." },
      { name: "initial", type: "object", desc: "Contract to prefill; presence turns on edit mode (Save changes + Cancel, template picker hidden)." },
      { name: "onsave", type: "function", desc: "Called instead of onadd with the validated contract when initial is set." },
      { name: "oncancel", type: "function", desc: "Called by the Cancel button in edit mode." },
      { name: "resetkey", type: "any", desc: "Change its value to re-seed state from the current initial." }
    ]
  },
  {
    id: "ContractJsonImport",
    label: "Contract JSON import",
    desc: "Paste or choose a .json file of contracts; validates against the versioned schema before importing.",
    hint: "100%,460px",
    usage: "Accepts a bare contract object, a bare array, or a {schema_version, contracts} envelope; older versions migrate forward. Import is all-or-nothing with per-item error lines.",
    props: [
      { name: "onadd", type: "function", desc: "Called once per contract with {name, description, latency_ms, ucr} after the whole import validates." }
    ]
  },
  {
    id: "ContractCsvImport",
    label: "Contract CSV import",
    desc: "Paste or choose a .csv of contracts with header-based column mapping and per-row validation.",
    hint: "100%,460px",
    usage: "Expects a header row naming name, description, latency_ms, ucr in any order; quoted fields and embedded commas are handled. Import is all-or-nothing with Row N error lines.",
    props: [
      { name: "onadd", type: "function", desc: "Called once per row with the validated contract after the whole import passes." }
    ]
  },
  {
    id: "ContractExport",
    label: "Contract export",
    desc: "Downloads the given contracts as a schema-versioned JSON file.",
    hint: "100%,220px",
    usage: "Pass the current contracts array; the button Blob-downloads {schema_version, contracts}. Standalone it shows sample data.",
    props: [
      { name: "contracts", type: "array", desc: "Contracts to export; the count line and button state follow its length." },
      { name: "filename", type: "string", desc: "Optional download name; defaults to agent-contracts-<date>.json." }
    ]
  },
  {
    id: "ChatAssistant",
    label: "Chat assistant",
    desc: "Chat panel that interviews you and drafts intake content you can accept into the form.",
    hint: "100%,480px",
    usage: "Talks to the AI service at localhost:8600 (works keyless in stub mode). When a reply includes a draft, Accept into form calls onaccept. Shows an offline line with input disabled when the service is unreachable.",
    props: [
      { name: "onaccept", type: "function", desc: "Called with the draft {problem_statement, opportunity, agent_rationale} when the user accepts it." }
    ]
  },
  {
    id: "CommentsPanel",
    label: "Comments panel",
    desc: "Reviewer comments for a wizard step: author, text, and timestamp.",
    hint: "100%,420px",
    usage: "Mount one per step with label set to the step name. Seed prior comments via comments; the panel appends new entries locally and reports them through onadd.",
    props: [
      { name: "label", type: "string", desc: "Step name rendered in the panel heading." },
      { name: "comments", type: "array", desc: "Existing [{author, text, created_at}] entries, read once at mount." },
      { name: "onadd", type: "function", desc: "Called with {author, text, created_at} when a comment is added." }
    ]
  },
  {
    id: "IdeationCanvas",
    label: "Ideation canvas",
    desc: "Structured step 1 fields: problem statement, opportunity, and agent rationale.",
    hint: "100%,480px",
    usage: "Mount in step 1. Seed with value (read once at mount); every field change reports the complete object through onchange.",
    props: [
      { name: "value", type: "object", desc: "{problem_statement, opportunity, agent_rationale} to seed the fields." },
      { name: "onchange", type: "function", desc: "Called with the full step-1 object on every field change." }
    ]
  },
  {
    id: "StakeholderMatrix",
    label: "Stakeholder matrix",
    desc: "Stakeholder roster with roles, stances, and a computed readiness summary.",
    hint: "100%,640px",
    usage: "Mount in step 2. Seed with value; each add/remove reports {stakeholders, readiness} through onchange — gate Continue on readiness.blockers in the parent.",
    props: [
      { name: "value", type: "object", desc: "{stakeholders: [{name, role, stance, notes}]} to seed the roster." },
      { name: "onchange", type: "function", desc: "Called with {stakeholders, readiness: {total, aligned, concerns, blockers}} on every change." }
    ]
  },
  {
    id: "ExecSignoff",
    label: "Exec sign-off",
    desc: "Executive approval records with decisions, comments, and delegation.",
    hint: "100%,560px",
    usage: "Mount in step 3. Seed with value; every change reports {approvals, approved} through onchange — approved is true with at least one approve and no rejects, gate Continue on it.",
    props: [
      { name: "value", type: "object", desc: "{approvals: [...]} to seed recorded decisions." },
      { name: "onchange", type: "function", desc: "Called with {approvals, approved} on every add/remove; delegated entries carry decided_by and delegation_reason." }
    ]
  },
  {
    id: "PathDecision",
    label: "Path decision",
    desc: "Delivery-path scoring grid with a final path choice and justification.",
    hint: "100%,560px",
    usage: "Mount in step 5. Seed with value; every change reports the grid and choice through onchange — decided is true once a path and justification exist, gate Submit on it.",
    props: [
      { name: "value", type: "object", desc: "{scores, chosen_path, justification} to seed the grid." },
      { name: "onchange", type: "function", desc: "Called with {scores, chosen_path, justification, decided} on every control change." }
    ]
  }
];
