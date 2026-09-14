// Run with: npm run test:lint
import assert from "node:assert/strict";
import { test } from "node:test";
import { lintSource, undefinedGapClasses } from "./lint-design.mjs";

const rules = (text, file = "src/App.jsx") => lintSource(text, file).map((p) => p.rule);

test("raw colors fail outside tokens.css and pass inside it", () => {
  assert.deepEqual(rules('<div style={{ color: "#0672CB" }} />'), ["raw-color"]);
  assert.deepEqual(rules(".x { background: #fff; }", "src/styles.css"), ["raw-color"]);
  assert.deepEqual(rules(".x { color: rgba(0, 0, 0, 0.5); }", "src/styles.css"), ["raw-color"]);
  assert.deepEqual(rules("  --dell-blue: #0672cb;", "src/tokens.css"), []);
  assert.deepEqual(rules(".x { color: var(--dell-blue); }", "src/styles.css"), []);
  assert.deepEqual(rules("<span>&#10003;</span>"), []);
});

test("border-radius outside the allowed set fails", () => {
  assert.deepEqual(rules(".x { border-radius: 8px; }", "src/styles.css"), ["border-radius"]);
  assert.deepEqual(rules(".x { border-radius: 999px; }", "src/styles.css"), ["border-radius"]);
  assert.deepEqual(rules("<div style={{ borderRadius: 12 }} />"), ["border-radius"]);
  assert.deepEqual(rules(".x { border-radius: 2px; }", "src/styles.css"), []);
  assert.deepEqual(rules(".x { border-radius: var(--radius-md); }", "src/styles.css"), []);
  assert.deepEqual(rules("<div style={{ borderRadius: 4 }} />"), []);
});

test("serif stacks fail, sans-serif passes", () => {
  assert.deepEqual(rules('body { font-family: Georgia, serif; }', "src/styles.css"), ["serif-font"]);
  assert.deepEqual(rules('body { font-family: "Roboto", Arial, sans-serif; }', "src/styles.css"), []);
});

test("banned patterns fail", () => {
  assert.deepEqual(rules(".label { text-transform: uppercase; }", "src/styles.css"), ["eyebrow"]);
  assert.deepEqual(rules('<div className="eyebrow">New</div>'), ["eyebrow"]);
  assert.deepEqual(rules("<div>Step {step} of 5</div>"), ["step-numbering"]);
  assert.deepEqual(rules("<ol>"), ["step-numbering"]);
  assert.deepEqual(rules("<hr />"), ["divider"]);
  assert.deepEqual(rules("<mark>important</mark>"), ["highlight"]);
  assert.deepEqual(rules('<span className="statusPill pill">Approved</span>'), ["pill"]);
  assert.deepEqual(rules('import { Check } from "lucide-react";'), ["icon"]);
  assert.deepEqual(rules("<svg viewBox='0 0 10 10' />"), ["icon"]);
  assert.deepEqual(rules('<button className="btn btn-primary">Go</button>'), ["generic-button-class"]);
  assert.deepEqual(rules(".btn { padding: 0; }", "src/styles.css"), ["generic-button-class"]);
  assert.deepEqual(rules('<div className="fx" style={{ gap: 28 }} />'), ["inline-gap"]);
});

test("clean Dell markup passes", () => {
  assert.deepEqual(rules('<button className="wzBtn wzBtnPrimary" onClick={go}>Continue to Spec Design</button>'), []);
  assert.deepEqual(rules('<div className="fx col gap28" style={{ marginTop: 28 }}>'), []);
});

test("design-lint-allow opts a line out", () => {
  assert.deepEqual(rules('<div style={{ color: "#000" }} /> {/* design-lint-allow: print proof */}'), []);
});

test("gap classes must be defined in CSS", () => {
  const sources = [
    ["src/styles.css", ".gap8 {\n  gap: var(--gap-8);\n}"],
    ["src/App.jsx", '<div className="fx gap8" />\n<div className="fx gap60" />'],
  ];
  assert.deepEqual(undefinedGapClasses(sources).map((p) => p.text), ["gap60"]);
});
