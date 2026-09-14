#!/usr/bin/env node
// Design lint: the Dell Support conventions as rules instead of review comments.
//
//   npm run lint:design          lint src/ and index.html, exit 1 on any violation
//
// A line can opt out of every rule with a trailing `design-lint-allow` comment
// naming the reason. Use it for genuine exceptions, not to silence a rule.
import { readdirSync, readFileSync, statSync } from "node:fs";
import { dirname, join, relative } from "node:path";
import { fileURLToPath } from "node:url";

// The only file allowed to hold raw color values.
export const TOKENS_FILE = "src/tokens.css";

const ALLOWED_RADII = new Set(["0", "0px", "2px", "3px", "4px"]);
const ALLOWED_RADIUS_VARS = /^var\(--radius-(sm|md|round)\)$/;

export const RULES = [
  {
    id: "raw-color",
    why: "Raw colors belong in src/tokens.css; use a var(--token).",
    skip: (file) => file === TOKENS_FILE,
    test: (line) =>
      /(?<![&\w])#(?:[0-9a-fA-F]{3,4}|[0-9a-fA-F]{6}|[0-9a-fA-F]{8})\b/.test(line) ||
      /\b(?:rgba?|hsla?)\(/.test(line),
  },
  {
    id: "border-radius",
    why: "Radius must be 0, 2-4px, or var(--radius-sm|md|round).",
    test: (line) => {
      const css = [...line.matchAll(/border-radius\s*:\s*([^;}]+)/g)].map((m) => m[1]);
      const jsx = [...line.matchAll(/borderRadius\s*:\s*("[^"]*"|'[^']*'|[\w.%-]+)/g)].map((m) => {
        const v = m[1].replace(/^["']|["']$/g, "");
        return /^\d+$/.test(v) ? `${v}px` : v;
      });
      return [...css, ...jsx].some((raw) => {
        const values = raw.trim().replace(/\s*!important$/, "").split(/\s+/);
        return values.some((v) => !ALLOWED_RADII.has(v) && !ALLOWED_RADIUS_VARS.test(v));
      });
    },
  },
  {
    id: "serif-font",
    why: "No serif type; use var(--font-sans).",
    test: (line) =>
      /font-?family[^;]*?(?<!sans-)\bserif\b/i.test(line) ||
      /\b(Georgia|Times New Roman|Garamond|Merriweather|Playfair|ui-serif)\b/.test(line),
  },
  {
    id: "eyebrow",
    why: "No eyebrow text (small uppercase labels above headings).",
    test: (line) =>
      /text-transform\s*:\s*uppercase|textTransform\s*:\s*["']uppercase/.test(line) ||
      /\beyebrow\b/i.test(line),
  },
  {
    id: "step-numbering",
    why: "No step numbering; steps are named, not numbered.",
    test: (line) =>
      /<ol\b|list-style(-type)?\s*:\s*(decimal|lower-|upper-)/.test(line) ||
      /\bStep\s+(\d+|\{[^}]*\}|\$\{[^}]*\})\s+of\b/.test(line),
  },
  {
    id: "divider",
    why: "No divider lines; separate with whitespace.",
    test: (line) => /<hr\b/.test(line),
  },
  {
    id: "highlight",
    why: "No highlighted text.",
    test: (line) => /<mark\b|\bhighlight(ed)?\b\s*[:=]|className="[^"]*\bhighlight/.test(line),
  },
  {
    id: "pill",
    why: "No pills or badges; state is plain words.",
    test: (line) => /\b(pill|badge|chip)s?\b/i.test(line) && /class(Name)?\s*=|^\s*\./.test(line),
  },
  {
    id: "icon",
    why: "No icons or icon libraries.",
    test: (line) =>
      /from\s+["'](lucide|react-icons|@heroicons|@fortawesome|@mui\/icons|@phosphor-icons|react-feather)/.test(line) ||
      /<svg\b|className="[^"]*\b(fa|fa-[\w-]+|material-icons|icon)\b/.test(line),
  },
  {
    id: "generic-button-class",
    why: "Page-level button classes are wzBtn*: child helmet styles clobber generic names like .btn.",
    test: (line) => /(^|[\s,{])\.btn\b|className="([^"]*\s)?btn(-[\w-]+)?(\s[^"]*)?"/.test(line),
  },
  {
    id: "inline-gap",
    why: "Use a .gapN class (scale in src/tokens.css), not an inline gap.",
    test: (line) => /style=\{\{[^}]*\bgap\s*:/.test(line),
  },
];

export function lintSource(text, file) {
  const problems = [];
  text.split("\n").forEach((line, i) => {
    if (line.includes("design-lint-allow")) return;
    for (const rule of RULES) {
      if (rule.skip?.(file)) continue;
      if (rule.test(line)) problems.push({ file, line: i + 1, rule: rule.id, why: rule.why, text: line.trim() });
    }
  });
  return problems;
}

// Every gapN class used in markup must be defined in CSS.
export function undefinedGapClasses(sources) {
  const defined = new Set();
  const used = [];
  for (const [file, text] of sources) {
    if (file.endsWith(".css")) for (const m of text.matchAll(/\.(gap\d+)\s*\{/g)) defined.add(m[1]);
    else
      text.split("\n").forEach((line, i) => {
        for (const m of line.matchAll(/className="([^"]*)"/g))
          for (const cls of m[1].split(/\s+/)) if (/^gap\d+$/.test(cls)) used.push({ file, line: i + 1, cls });
      });
  }
  return used
    .filter((u) => !defined.has(u.cls))
    .map((u) => ({ file: u.file, line: u.line, rule: "undefined-gap", why: `.${u.cls} is not defined; add it to the gap scale.`, text: u.cls }));
}

function walk(dir, out = []) {
  for (const name of readdirSync(dir)) {
    const path = join(dir, name);
    if (statSync(path).isDirectory()) walk(path, out);
    else if (/\.(css|jsx?|html)$/.test(name)) out.push(path);
  }
  return out;
}

export function lintProject(root) {
  const files = [...walk(join(root, "src")), join(root, "index.html")];
  const sources = files.map((f) => [relative(root, f), readFileSync(f, "utf8")]);
  return [...sources.flatMap(([file, text]) => lintSource(text, file)), ...undefinedGapClasses(sources)];
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const root = join(dirname(fileURLToPath(import.meta.url)), "..");
  const problems = lintProject(root);
  for (const p of problems) console.log(`${p.file}:${p.line}  ${p.rule}  ${p.why}\n    ${p.text}`);
  if (problems.length) {
    console.log(`\n${problems.length} design lint violation${problems.length === 1 ? "" : "s"}.`);
    process.exit(1);
  }
  console.log("Design lint passed.");
}
