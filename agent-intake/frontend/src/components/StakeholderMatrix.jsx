import { useState } from "react";

function readiness(list) {
  return {
    total: list.length,
    aligned: list.filter((s) => s.stance === "align").length,
    concerns: list.filter((s) => s.stance === "concern").length,
    blockers: list.filter((s) => s.stance === "blocker").length,
  };
}

export default function StakeholderMatrix({ value, onChange }) {
  const [stakeholders, setStakeholders] = useState(() =>
    Array.isArray(value?.stakeholders) ? value.stakeholders.slice() : []
  );
  const [fName, setName] = useState("");
  const [fRole, setRole] = useState("");
  const [fStance, setStance] = useState("align");
  const [fNotes, setNotes] = useState("");
  const [errors, setErrors] = useState([]);

  const emit = (list) => onChange?.({ stakeholders: list, readiness: readiness(list) });

  const remove = (i) => {
    const next = stakeholders.filter((_, j) => j !== i);
    setStakeholders(next);
    emit(next);
  };

  const add = () => {
    const errs = [];
    if (fName.trim() === "") errs.push("Name is required.");
    if (fRole.trim() === "") errs.push("Role is required.");
    if (errs.length > 0) {
      setErrors(errs);
      return;
    }
    const entry = {
      name: fName.trim(),
      role: fRole.trim(),
      stance: fStance,
      notes: fNotes.trim(),
    };
    const next = stakeholders.concat([entry]);
    setStakeholders(next);
    setName("");
    setRole("");
    setStance("align");
    setNotes("");
    setErrors([]);
    emit(next);
  };

  const r = readiness(stakeholders);
  const readinessText =
    `${r.total} stakeholder${r.total === 1 ? "" : "s"}: ` +
    `${r.aligned} aligned, ${r.concerns} concern${r.concerns === 1 ? "" : "s"}, ` +
    `${r.blockers} blocker${r.blockers === 1 ? "" : "s"}.`;

  return (
    <div className="fx col" style={{ gap: 20, maxWidth: 640 }}>
      {stakeholders.length > 0 && (
        <div style={{ fontSize: 14, color: "var(--ink)" }}>{readinessText}</div>
      )}
      {stakeholders.map((s, i) => (
        <div className="row" key={i}>
          <div className="fx col gap4" style={{ minWidth: 0 }}>
            <div className="rowName">{s.name}</div>
            <div className="muted" style={{ fontSize: 14 }}>Role: {s.role}</div>
            <div className="muted" style={{ fontSize: 14 }}>Stance: {s.stance}</div>
            {s.notes && (
              <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>{s.notes}</div>
            )}
          </div>
          <button className="wzBtn wzBtnSecondary wzBtnSmall" onClick={() => remove(i)}>
            Remove
          </button>
        </div>
      ))}

      <div className="fx col" style={{ gap: 14 }}>
        <div className="fx col gap8">
          <div className="lbl">Name</div>
          <input className="field" type="text" value={fName} onChange={(e) => setName(e.target.value)} />
        </div>
        <div className="fx col gap8">
          <div className="lbl">Role</div>
          <input className="field" type="text" value={fRole} onChange={(e) => setRole(e.target.value)} />
        </div>
        <div className="fx col gap8">
          <div className="lbl">Stance</div>
          <select
            className="field"
            style={{ resize: "none" }}
            value={fStance}
            onChange={(e) => setStance(e.target.value)}
          >
            <option value="align">Align</option>
            <option value="concern">Concern</option>
            <option value="blocker">Blocker</option>
          </select>
        </div>
        <div className="fx col gap8">
          <div className="lbl">Notes</div>
          <textarea className="field" rows={3} value={fNotes} onChange={(e) => setNotes(e.target.value)} />
        </div>
        {errors.map((err, i) => (
          <div className="err" key={i}>{err}</div>
        ))}
        <div>
          <button className="wzBtn wzBtnPrimary" onClick={add}>Add stakeholder</button>
        </div>
      </div>
    </div>
  );
}
