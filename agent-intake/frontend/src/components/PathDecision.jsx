import { useState } from "react";

const PATHS = ["build", "buy", "extend", "pilot"];
const LABELS = { build: "Build", buy: "Buy", extend: "Extend", pilot: "Pilot" };

export default function PathDecision({ value, onChange }) {
  const [scores, setScores] = useState(() => {
    const s = value?.scores || {};
    const out = {};
    PATHS.forEach((p) => {
      out[p] = s[p]
        ? { cost: s[p].cost, time_to_value: s[p].time_to_value, risk: s[p].risk }
        : { cost: 3, time_to_value: 3, risk: 3 };
    });
    return out;
  });
  const [chosenPath, setChosenPath] = useState(value?.chosen_path || "");
  const [justification, setJustification] = useState(value?.justification || "");

  const emit = (next) => {
    const st = { scores, chosen_path: chosenPath, justification, ...next };
    const decided = st.chosen_path !== "" && st.justification.trim() !== "";
    onChange?.({
      scores: st.scores,
      chosen_path: st.chosen_path,
      justification: st.justification.trim(),
      decided,
    });
  };

  const setScore = (path, key, e) => {
    const val = parseInt(e.target.value, 10);
    const nextScores = { ...scores, [path]: { ...scores[path], [key]: val } };
    setScores(nextScores);
    emit({ scores: nextScores });
  };

  const totals = {};
  PATHS.forEach((p) => {
    const s = scores[p];
    totals[p] = s.cost + s.time_to_value + s.risk;
  });
  const best = PATHS.reduce((a, b) => (totals[b] > totals[a] ? b : a), PATHS[0]);

  return (
    <div className="fx col" style={{ gap: 28, maxWidth: 640 }}>
      <div className="fx col gap12">
        <div className="sectionHeading">Score the candidate paths</div>
        <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>
          Score each path from 1 to 5 per criterion. Risk is scored so that higher means lower risk.
        </div>
        <div className="grid">
          <div className="hdr">Path</div>
          <div className="hdr">Cost</div>
          <div className="hdr">Time to value</div>
          <div className="hdr">Risk</div>
          <div className="hdr">Total</div>
          {PATHS.map((p) => (
            <PathRow
              key={p}
              label={LABELS[p]}
              score={scores[p]}
              total={totals[p]}
              onCost={(e) => setScore(p, "cost", e)}
              onTime={(e) => setScore(p, "time_to_value", e)}
              onRisk={(e) => setScore(p, "risk", e)}
            />
          ))}
        </div>
        <div className="muted" style={{ fontSize: 14 }}>Highest score: {LABELS[best]}.</div>
      </div>

      <div className="fx col gap16">
        <div>
          <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Delivery path</label>
          <select
            className="inp"
            style={{ maxWidth: 280 }}
            value={chosenPath}
            onChange={(e) => {
              setChosenPath(e.target.value);
              emit({ chosen_path: e.target.value });
            }}
          >
            <option value="">Select a path</option>
            <option value="build">Build</option>
            <option value="buy">Buy</option>
            <option value="extend">Extend</option>
            <option value="pilot">Pilot</option>
          </select>
        </div>
        <div>
          <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Justification</label>
          <textarea
            className="inp"
            style={{ maxWidth: 640 }}
            rows={4}
            value={justification}
            onChange={(e) => {
              setJustification(e.target.value);
              emit({ justification: e.target.value });
            }}
          />
          <div className="muted" style={{ fontSize: 13, marginTop: 4 }}>
            Required before the intake can be submitted.
          </div>
        </div>
      </div>
    </div>
  );
}

function ScoreSelect({ value, onChange }) {
  return (
    <select className="cell" value={String(value)} onChange={onChange}>
      {[1, 2, 3, 4, 5].map((n) => (
        <option key={n} value={n}>{n}</option>
      ))}
    </select>
  );
}

function PathRow({ label, score, total, onCost, onTime, onRisk }) {
  return (
    <>
      <div className="pathLbl">{label}</div>
      <ScoreSelect value={score.cost} onChange={onCost} />
      <ScoreSelect value={score.time_to_value} onChange={onTime} />
      <ScoreSelect value={score.risk} onChange={onRisk} />
      <div className="total">{total}</div>
    </>
  );
}
