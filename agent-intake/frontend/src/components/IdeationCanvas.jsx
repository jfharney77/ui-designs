import { useState, useEffect, useRef } from "react";

// Problem / opportunity / rationale. Controlled by the parent via `value`
// (read once at mount, re-seeded when `resetKey` changes) and reports the full
// object up on every change.
export default function IdeationCanvas({ value, onChange, resetKey }) {
  const seed = () => ({
    problem_statement: value?.problem_statement ?? "",
    opportunity: value?.opportunity ?? "",
    agent_rationale: value?.agent_rationale ?? "",
  });
  const [state, setState] = useState(seed);
  const firstRun = useRef(true);

  // Re-seed when the parent bumps resetKey (e.g. an intake type was chosen).
  useEffect(() => {
    if (firstRun.current) {
      firstRun.current = false;
      return;
    }
    setState(seed());
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [resetKey]);

  const emit = (patch) => {
    const full = { ...state, ...patch };
    setState(full);
    onChange?.(full);
  };

  return (
    <div className="fx col" style={{ gap: 20, maxWidth: 640 }}>
      <div className="fx col gap8">
        <div className="lbl">Problem statement</div>
        <div className="help">Who has this problem and how often does it occur?</div>
        <textarea
          className="field"
          rows={4}
          value={state.problem_statement}
          onChange={(e) => emit({ problem_statement: e.target.value })}
        />
      </div>
      <div className="fx col gap8">
        <div className="lbl">Opportunity</div>
        <div className="help">
          What improves if this is solved, and roughly how much is that worth?
        </div>
        <textarea
          className="field"
          rows={4}
          value={state.opportunity}
          onChange={(e) => emit({ opportunity: e.target.value })}
        />
      </div>
      <div className="fx col gap8">
        <div className="lbl">Why an agent</div>
        <div className="help">
          Why is an agent the right shape, versus a script, dashboard, or human process?
        </div>
        <textarea
          className="field"
          rows={4}
          value={state.agent_rationale}
          onChange={(e) => emit({ agent_rationale: e.target.value })}
        />
      </div>
    </div>
  );
}
