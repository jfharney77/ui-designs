import { useState, useEffect, useRef } from "react";

const TEMPLATES = [
  { id: "triage", label: "Triage agent", name: "Triage Agent", description: "Routes inbound items to the right queue.", latency: "800", ucr: "0.95" },
  { id: "summarization", label: "Summarization agent", name: "Summarization Agent", description: "Condenses documents and threads into short summaries.", latency: "3000", ucr: "0.9" },
  { id: "retrieval", label: "Retrieval agent", name: "Retrieval Agent", description: "Answers questions from a knowledge base.", latency: "1500", ucr: "0.92" },
  { id: "escalation", label: "Escalation agent", name: "Escalation Agent", description: "Detects cases that need a human and hands them off.", latency: "500", ucr: "0.99" },
  { id: "monitoring", label: "Monitoring agent", name: "Monitoring Agent", description: "Watches event streams and raises alerts.", latency: "1000", ucr: "0.97" },
];

function fieldsFrom(initial) {
  if (initial && typeof initial === "object") {
    return {
      name: String(initial.name ?? ""),
      description: String(initial.description ?? ""),
      latency: initial.latency_ms === undefined ? "" : String(initial.latency_ms),
      ucr: initial.ucr === undefined ? "" : String(initial.ucr),
    };
  }
  return { name: "", description: "", latency: "", ucr: "" };
}

// Used both to add a new contract (onAdd) and to edit an existing one (initial +
// onSave/onCancel). Re-seeds from `initial` when `resetKey` changes.
export default function ContractManualEntry({ initial, onAdd, onSave, onCancel, resetKey }) {
  const isEdit = !!initial;
  const [selectedTemplate, setSelectedTemplate] = useState("");
  const [fields, setFields] = useState(() => fieldsFrom(initial));
  const [errors, setErrors] = useState([]);
  const firstRun = useRef(true);

  useEffect(() => {
    if (firstRun.current) {
      firstRun.current = false;
      return;
    }
    setSelectedTemplate("");
    setFields(fieldsFrom(initial));
    setErrors([]);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [resetKey]);

  const set = (patch) => setFields((f) => ({ ...f, ...patch }));

  const onTemplate = (id) => {
    if (id === "") {
      setSelectedTemplate("");
      setFields({ name: "", description: "", latency: "", ucr: "" });
      return;
    }
    const t = TEMPLATES.find((x) => x.id === id);
    if (t) {
      setSelectedTemplate(id);
      setFields({ name: t.name, description: t.description, latency: t.latency, ucr: t.ucr });
    }
  };

  const tpl = TEMPLATES.find((t) => t.id === selectedTemplate);
  const lms = Number(fields.latency);
  const u = Number(fields.ucr);
  const validLat = fields.latency !== "" && isFinite(lms) && lms > 0;
  const validUcr = fields.ucr !== "" && isFinite(u) && u >= 0 && u <= 1;

  let derivedCommit = "";
  let derivedFollowup = "";
  if (validLat && validUcr) {
    const latTxt = lms < 1000 ? `${lms} ms` : `${Math.round(lms / 100) / 10} s`;
    const pct = Math.round(u * 10000) / 100;
    const unresolved = Math.round((1 - u) * 1000);
    derivedCommit = `This contract commits to responding within ${latTxt} and resolving ${pct}% of cases without human help.`;
    derivedFollowup =
      unresolved === 0
        ? "No cases per 1,000 are expected to need human follow-up."
        : `Up to ${unresolved} ${unresolved === 1 ? "case" : "cases"} per 1,000 may need human follow-up.`;
  }

  const submit = () => {
    const errs = [];
    const name = fields.name.trim();
    const description = fields.description.trim();
    const latency_ms = Number(fields.latency);
    const ucr = Number(fields.ucr);
    if (name === "") errs.push("Name is required.");
    if (description === "") errs.push("Description is required.");
    if (fields.latency === "" || !isFinite(latency_ms) || latency_ms <= 0)
      errs.push("Latency guarantee must be a number greater than 0.");
    if (fields.ucr === "" || !isFinite(ucr) || ucr < 0 || ucr > 1)
      errs.push("UCR guarantee must be a number between 0 and 1.");
    if (errs.length > 0) {
      setErrors(errs);
      return;
    }
    const contract = { name, description, latency_ms, ucr };
    if (isEdit) {
      onSave?.(contract);
      setErrors([]);
    } else {
      onAdd?.(contract);
      setFields({ name: "", description: "", latency: "", ucr: "" });
      setSelectedTemplate("");
      setErrors([]);
    }
  };

  return (
    <div className="fx col gap16" style={{ maxWidth: 560 }}>
      {isEdit ? (
        <div className="lbl">Editing: {String(initial.name ?? "")}</div>
      ) : (
        <div className="fx col gap4">
          <label className="lbl" htmlFor="cme-template">Start from a template</label>
          <select
            className="inp"
            id="cme-template"
            style={{ maxWidth: 560 }}
            value={selectedTemplate}
            onChange={(e) => onTemplate(e.target.value)}
          >
            <option value="">Start from blank</option>
            {TEMPLATES.map((t) => (
              <option key={t.id} value={t.id}>{t.label}</option>
            ))}
          </select>
          {tpl && <div className="helper">{tpl.description}</div>}
        </div>
      )}
      <div className="fx col gap4">
        <label className="lbl" htmlFor="cme-name">Name</label>
        <input
          className="inp"
          id="cme-name"
          style={{ maxWidth: 560 }}
          type="text"
          value={fields.name}
          onChange={(e) => set({ name: e.target.value })}
        />
      </div>
      <div className="fx col gap4">
        <label className="lbl" htmlFor="cme-desc">Description</label>
        <textarea
          className="inp"
          id="cme-desc"
          style={{ maxWidth: 560 }}
          rows={3}
          value={fields.description}
          onChange={(e) => set({ description: e.target.value })}
        />
      </div>
      <div className="fx col gap4">
        <label className="lbl" htmlFor="cme-latency">Latency guarantee (ms)</label>
        <input
          className="inp"
          id="cme-latency"
          style={{ maxWidth: 560 }}
          type="number"
          min="1"
          value={fields.latency}
          onChange={(e) => set({ latency: e.target.value })}
        />
      </div>
      <div className="fx col gap4">
        <label className="lbl" htmlFor="cme-ucr">UCR guarantee</label>
        <input
          className="inp"
          id="cme-ucr"
          style={{ maxWidth: 560 }}
          type="number"
          min="0"
          max="1"
          step="0.01"
          value={fields.ucr}
          onChange={(e) => set({ ucr: e.target.value })}
        />
        <div className="helper">Fraction between 0 and 1</div>
      </div>
      {derivedCommit !== "" && (
        <div className="fx col gap4">
          <div className="helper">{derivedCommit}</div>
          <div className="helper">{derivedFollowup}</div>
        </div>
      )}
      {errors.length > 0 && (
        <div className="fx col gap4">
          {errors.map((err, i) => (
            <div className="err" key={i}>{err}</div>
          ))}
        </div>
      )}
      <div className="fx ac gap12">
        <button className="wzBtn wzBtnPrimary" onClick={submit}>
          {isEdit ? "Save changes" : "Add contract"}
        </button>
        {isEdit && (
          <button className="wzBtn wzBtnSecondary" onClick={() => onCancel?.()}>Cancel</button>
        )}
      </div>
    </div>
  );
}
