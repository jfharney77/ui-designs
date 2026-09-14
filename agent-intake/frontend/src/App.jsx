import { useEffect, useMemo, useRef, useState } from "react";
import { API_BASE } from "./config.js";
import IdeationCanvas from "./components/IdeationCanvas.jsx";
import StakeholderMatrix from "./components/StakeholderMatrix.jsx";
import ExecSignoff from "./components/ExecSignoff.jsx";
import PathDecision from "./components/PathDecision.jsx";
import CommentsPanel from "./components/CommentsPanel.jsx";
import ContractManualEntry from "./components/ContractManualEntry.jsx";
import ContractJsonImport from "./components/ContractJsonImport.jsx";
import ContractCsvImport from "./components/ContractCsvImport.jsx";
import ContractExport from "./components/ContractExport.jsx";

const DRAFT_KEY = "agent-intake:draft:v1";

const DEFS = [
  { title: "Ideate", desc: "Capture the raw idea. Humans frame the problem, sketch the opportunity, and articulate why an agent is the right shape for it." },
  { title: "Assess & Align", desc: "Evaluate feasibility and fit. Stakeholders weigh the idea against strategy, constraints, and existing work, and align on whether to carry it forward." },
  { title: "Exec Sign-off", desc: "Executive review of the aligned proposal. A named approver signs off before any design investment is made." },
  { title: "Spec Design", desc: "Define each proposed agent's use case and its agent contract: name, description, latency guarantee, and UCR guarantee. Contracts must be defined before submitting for approval." },
  { title: "Path Decision", desc: "Review the full intake record, decide the delivery path for the specified agent, and submit." },
];

const TYPE_DRAFTS = {
  "customer-support": {
    problem_statement: "Support volume is growing faster than the team; routine requests wait behind complex ones and response times are slipping.",
    opportunity: "Deflect or accelerate the routine share of requests, cutting first-response time and freeing specialists for the hard cases.",
    agent_rationale: "The work is conversational, high-volume, and pattern-heavy — an agent can triage and resolve within guardrails where a static FAQ or script cannot.",
  },
  "internal-tooling": {
    problem_statement: "An internal workflow depends on manual, repetitive steps across several tools, costing hours per week and inviting copy-paste errors.",
    opportunity: "Automate the cross-tool handoffs end to end so the team spends time on judgment calls rather than mechanics.",
    agent_rationale: "The task chain needs light reasoning between tool calls (matching, summarizing, exception handling), which is agent-shaped rather than a fixed pipeline.",
  },
  "data-processing": {
    problem_statement: "Incoming data needs cleaning, enrichment, and validation before use, and the current process is slow, inconsistent, and hard to audit.",
    opportunity: "Standardize and speed up the pipeline while producing an auditable record of every transformation decision.",
    agent_rationale: "Records vary enough that rule-based validation misses cases; an agent can classify and enrich ambiguous records and escalate the truly unclear ones.",
  },
};

const TYPE_LABELS = {
  "customer-support": "Customer-support agent",
  "internal-tooling": "Internal-tooling agent",
  "data-processing": "Data-processing agent",
};

function freshState() {
  return {
    step: 1,
    submitted: false,
    contracts: [],
    entryMode: "manual",
    editingIndex: -1,
    intake_type: "",
    ideation: null,
    ideationSeed: 0,
    stakeholders: null,
    signoff: null,
    pathdecision: null,
    comments: { 1: [], 2: [], 3: [], 4: [], 5: [] },
    gateError: "",
    checking: false,
    backendNote: "",
    draftRestoredAt: "",
  };
}

// The record the server judges: the same shape whether checking a step or submitting.
function buildPayload(st) {
  const commentsByTitle = {};
  DEFS.forEach((def, i) => {
    commentsByTitle[def.title] = st.comments[i + 1] || [];
  });
  return {
    steps: DEFS.map((x) => x.title),
    intake_type: st.intake_type,
    ideation: st.ideation,
    stakeholders: st.stakeholders,
    signoff: st.signoff,
    contracts: st.contracts,
    pathdecision: st.pathdecision,
    comments: commentsByTitle,
  };
}

const failureText = (failures) => failures.map((f) => f.message).join(" ");

const unreachableText = () =>
  `Can't reach the intake service at ${API_BASE}, so this step can't be checked. Your draft is saved in this browser. Start the backend and try again.`;

function loadDraft() {
  try {
    const raw = window.localStorage.getItem(DRAFT_KEY);
    if (!raw) return null;
    const dr = JSON.parse(raw);
    if (!dr || typeof dr !== "object") return null;
    return {
      step: Math.min(5, Math.max(1, dr.step || 1)),
      intake_type: dr.intake_type || "",
      ideation: dr.ideation || null,
      stakeholders: dr.stakeholders || null,
      signoff: dr.signoff || null,
      contracts: Array.isArray(dr.contracts) ? dr.contracts : [],
      pathdecision: dr.pathdecision || null,
      comments:
        dr.comments && typeof dr.comments === "object"
          ? { 1: [], 2: [], 3: [], 4: [], 5: [], ...dr.comments }
          : { 1: [], 2: [], 3: [], 4: [], 5: [] },
      draftRestoredAt: dr.savedAt || "",
    };
  } catch {
    return null;
  }
}

export default function App() {
  const [state, setState] = useState(() => {
    const base = freshState();
    const dr = loadDraft();
    return dr ? { ...base, ...dr } : base;
  });

  const patch = (p) => setState((s) => ({ ...s, ...p }));

  // Async handlers (and the keyboard listener bound once) read the latest state here.
  const stateRef = useRef(state);
  stateRef.current = state;

  const hasWork = (st) => {
    const anyComments = [1, 2, 3, 4, 5].some((k) => (st.comments[k] || []).length > 0);
    return !!(
      st.intake_type ||
      st.ideation ||
      st.stakeholders ||
      st.signoff ||
      st.pathdecision ||
      st.contracts.length > 0 ||
      anyComments ||
      st.step > 1
    );
  };

  // Debounced draft persistence (800ms), mirroring the prototype.
  const saveTimer = useRef(null);
  useEffect(() => {
    if (saveTimer.current) clearTimeout(saveTimer.current);
    saveTimer.current = setTimeout(() => {
      try {
        if (state.submitted) return;
        if (!hasWork(state)) {
          window.localStorage.removeItem(DRAFT_KEY);
          return;
        }
        window.localStorage.setItem(
          DRAFT_KEY,
          JSON.stringify({
            savedAt: new Date().toISOString(),
            step: state.step,
            intake_type: state.intake_type,
            ideation: state.ideation,
            stakeholders: state.stakeholders,
            signoff: state.signoff,
            contracts: state.contracts,
            pathdecision: state.pathdecision,
            comments: state.comments,
          })
        );
      } catch {
        /* ignore quota / serialization errors */
      }
    }, 800);
    return () => {
      if (saveTimer.current) clearTimeout(saveTimer.current);
    };
  }, [state]);

  const clearDraft = () => {
    try {
      window.localStorage.removeItem(DRAFT_KEY);
    } catch {
      /* ignore */
    }
  };

  // Gates are decided by the server (backend/gates.py). The wizard advances only
  // when POST /api/intakes/check says the current step and every earlier one pass.
  const goNext = async () => {
    const st = stateRef.current;
    if (st.submitted || st.step >= 5 || st.checking) return;
    patch({ checking: true, gateError: "" });
    try {
      const r = await fetch(`${API_BASE}/api/intakes/check?step=${st.step}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(buildPayload(st)),
      });
      if (!r.ok) {
        patch({ checking: false, gateError: `The intake service couldn't check this step (status ${r.status}).` });
        return;
      }
      const verdict = await r.json();
      setState((s) => {
        if (!verdict.ok) return { ...s, checking: false, gateError: failureText(verdict.failures) };
        // Ignore a stale verdict if the user moved while the check was in flight.
        if (s.step !== st.step) return { ...s, checking: false };
        return { ...s, step: s.step + 1, checking: false, gateError: "" };
      });
    } catch {
      patch({ checking: false, gateError: unreachableText() });
    }
  };

  const goBack = () => {
    setState((st) => {
      if (st.submitted || st.checking || st.step <= 1) return st;
      return { ...st, step: st.step - 1, gateError: "" };
    });
  };

  // Keyboard nav (Alt+Arrows), ignored while typing; beforeunload guard.
  useEffect(() => {
    const onKey = (e) => {
      if (!e.altKey) return;
      const tag = document.activeElement?.tagName ?? "";
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT") return;
      if (e.key === "ArrowRight") { e.preventDefault(); goNext(); }
      if (e.key === "ArrowLeft") { e.preventDefault(); goBack(); }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  useEffect(() => {
    const onBeforeUnload = (e) => {
      if (hasWork(state) && !state.submitted) {
        e.preventDefault();
        e.returnValue = "";
      }
    };
    window.addEventListener("beforeunload", onBeforeUnload);
    return () => window.removeEventListener("beforeunload", onBeforeUnload);
  }, [state]);

  const setIntakeType = (k) => {
    if (!k) {
      patch({ intake_type: "" });
      return;
    }
    const t = TYPE_DRAFTS[k];
    setState((s) => ({
      ...s,
      intake_type: k,
      ideation: {
        problem_statement: t.problem_statement,
        opportunity: t.opportunity,
        agent_rationale: t.agent_rationale,
      },
      ideationSeed: s.ideationSeed + 1,
    }));
  };

  const addComment = (entry) => {
    setState((s) => {
      const all = { ...s.comments };
      all[s.step] = (all[s.step] || []).concat([entry]);
      return { ...s, comments: all };
    });
  };

  const addContract = (c) =>
    setState((s) => ({ ...s, contracts: s.contracts.concat([c]), gateError: "" }));

  // Submission is final only when the server accepts it. A gate failure sends the
  // user back to the earliest step that failed, with the server's own message.
  const submit = async () => {
    const st = stateRef.current;
    if (st.submitted || st.checking) return;
    const payload = { completedAt: new Date().toISOString(), ...buildPayload(st) };
    patch({ checking: true, gateError: "" });
    let r;
    try {
      r = await fetch(`${API_BASE}/api/intakes`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });
    } catch {
      patch({ checking: false, gateError: unreachableText() });
      return;
    }
    if (r.status === 422) {
      const body = await r.json().catch(() => null);
      const failures = body?.detail?.failures;
      if (Array.isArray(failures) && failures.length > 0) {
        patch({ checking: false, step: failures[0].step, gateError: failureText(failures) });
        return;
      }
    }
    if (!r.ok) {
      patch({ checking: false, gateError: `The intake service didn't save the intake (status ${r.status}).` });
      return;
    }
    const record = await r.json().catch(() => ({}));
    clearDraft();
    patch({
      submitted: true,
      checking: false,
      gateError: "",
      draftRestoredAt: "",
      backendNote: record.id ? `Saved as intake ${record.id}.` : "Saved.",
    });
    const detail = { ...payload, id: record.id };
    window.dispatchEvent(new CustomEvent("intake:submitted", { detail }));
    console.info("intake:submitted", detail);
  };

  const restart = () => {
    clearDraft();
    setState(freshState());
  };
  const discardDraft = () => {
    clearDraft();
    setState(freshState());
  };

  const { step, submitted } = state;
  const def = DEFS[step - 1];
  const contracts = state.contracts;
  const editing = state.editingIndex >= 0 && state.editingIndex < contracts.length;
  const ideation = state.ideation || { problem_statement: "", opportunity: "", agent_rationale: "" };
  const readiness = state.stakeholders?.readiness ?? null;

  const steps = DEFS.map((d, i) => {
    const n = i + 1;
    const done = submitted || n < step;
    const active = !submitted && n === step;
    return {
      title: d.title,
      done,
      cls: "stepBox" + (done ? " stepBoxDone" : active ? " stepBoxActive" : ""),
      aria: active ? "step" : "false",
    };
  });

  const summaryRows = useMemo(
    () => [
      { label: "Intake type", value: state.intake_type ? TYPE_LABELS[state.intake_type] : "Not provided." },
      { label: "Problem", value: ideation.problem_statement || "Not provided." },
      { label: "Opportunity", value: ideation.opportunity || "Not provided." },
      { label: "Why an agent", value: ideation.agent_rationale || "Not provided." },
      {
        label: "Stakeholders",
        value: readiness
          ? `${readiness.total} stakeholders — ${readiness.aligned} aligned, ${readiness.concerns} concerns, ${readiness.blockers} blockers`
          : "Not provided.",
      },
      {
        label: "Exec sign-off",
        value: state.signoff
          ? `${state.signoff.approved ? "Approved" : "Not approved"} — ${state.signoff.approvals.length} decision${state.signoff.approvals.length === 1 ? "" : "s"} recorded`
          : "Not provided.",
      },
      {
        label: "Contracts",
        value: contracts.length
          ? `${contracts.length} contract${contracts.length === 1 ? "" : "s"}: ${contracts.map((c) => c.name).join(", ")}`
          : "None defined.",
      },
    ],
    [state, ideation, readiness, contracts]
  );

  const stepComments = state.comments[step] || [];
  const draftNote =
    state.draftRestoredAt !== ""
      ? `Draft from ${new Date(state.draftRestoredAt).toLocaleString()} restored.`
      : "";

  return (
    <div className="fx col pageBg" data-screen-label="Agent Intake">
      {/* Top header */}
      <div className="noPrint" style={{ background: "#fff", borderBottom: "1px solid var(--border)" }}>
        <div className="fx ac jb" style={{ width: "min(1180px,94vw)", margin: "0 auto", height: 56 }}>
          <div className="fx ac" style={{ gap: 36 }}>
            <img src="/delllogo.png" alt="Dell Technologies" style={{ height: 28, width: "auto", display: "block" }} />
            <div className="fx ac navLinks" style={{ gap: 24, fontSize: 14, color: "var(--ink)" }}>
              <span>Products</span>
              <span>Solutions</span>
              <span>Services</span>
              <span style={{ color: "var(--dell-blue)", fontWeight: 700 }}>Support</span>
            </div>
          </div>
          <div className="muted" style={{ fontSize: 14 }}>Sign In</div>
        </div>
      </div>

      {/* Intro band */}
      <div style={{ background: "#fff" }}>
        <div className="fx col gap12" style={{ width: "min(960px,92vw)", margin: "0 auto", padding: "48px 0" }}>
          <div className="pageTitle">New agent intake process</div>
          <div className="muted" style={{ fontSize: 16, maxWidth: "64ch", lineHeight: 1.5 }}>
            Five human-in-the-loop checkpoints take a proposal from raw idea to a committed delivery path.
          </div>
        </div>
      </div>

      {/* Content column */}
      <div
        className="fx col gap32 contentCol"
        style={{ width: "min(960px,92vw)", margin: "0 auto", padding: "32px 0 80px" }}
      >
        {/* Step tracker */}
        <div className="fx stepRow noPrint" style={{ gap: 8 }} role="list">
          {steps.map((s, i) => (
            <div className={s.cls} role="listitem" aria-current={s.aria} key={i}>
              {s.done && <span className="check">✓</span>}
              <span>{s.title}</span>
            </div>
          ))}
        </div>

        {!submitted && (
          <div className="card fx col wzCard">
            {state.draftRestoredAt !== "" && (
              <div className="fx ac jb noPrint" style={{ marginBottom: 20, gap: 16 }}>
                <div className="muted" style={{ fontSize: 14 }}>{draftNote}</div>
                <button className="wzBtn wzBtnSecondary wzBtnSmall" onClick={discardDraft}>
                  Discard draft
                </button>
              </div>
            )}
            <div className="stepTitle">{def.title}</div>
            <div className="muted" style={{ fontSize: 15, lineHeight: 1.55, maxWidth: "64ch", marginTop: 12 }}>
              {def.desc}
            </div>

            {step === 1 && (
              <div className="fx col" style={{ gap: 28, marginTop: 28 }}>
                <div className="fx col gap8">
                  <div className="fieldLabel">Start from an intake type</div>
                  <select
                    className="sel"
                    value={state.intake_type}
                    onChange={(e) => setIntakeType(e.target.value)}
                    aria-label="Start from an intake type"
                  >
                    <option value="">Start from an intake type</option>
                    <option value="customer-support">Customer-support agent</option>
                    <option value="internal-tooling">Internal-tooling agent</option>
                    <option value="data-processing">Data-processing agent</option>
                  </select>
                  <div className="muted" style={{ fontSize: 14 }}>
                    Selecting a type replaces the fields below with a starting draft.
                  </div>
                </div>
                <IdeationCanvas
                  value={state.ideation}
                  resetKey={state.ideationSeed}
                  onChange={(full) => patch({ ideation: full })}
                />
                <div className="noPrint">
                  <CommentsPanel
                    key={`c1-${step}`}
                    label={def.title}
                    comments={stepComments}
                    onAdd={addComment}
                  />
                </div>
              </div>
            )}

            {step === 2 && (
              <div className="fx col" style={{ gap: 28, marginTop: 28 }}>
                <StakeholderMatrix
                  value={state.stakeholders}
                  onChange={(full) => patch({ stakeholders: full })}
                />
                <div className="noPrint">
                  <CommentsPanel key={`c2-${step}`} label={def.title} comments={stepComments} onAdd={addComment} />
                </div>
              </div>
            )}

            {step === 3 && (
              <div className="fx col" style={{ gap: 28, marginTop: 28 }}>
                <ExecSignoff value={state.signoff} onChange={(full) => patch({ signoff: full })} />
                <div className="noPrint">
                  <CommentsPanel key={`c3-${step}`} label={def.title} comments={stepComments} onAdd={addComment} />
                </div>
              </div>
            )}

            {step === 4 && (
              <div className="fx col" style={{ gap: 28, marginTop: 28 }}>
                <div className="fx col gap12">
                  <div className="sectionHeading">Agent contracts</div>
                  {contracts.length === 0 && (
                    <div className="muted" style={{ fontSize: 14 }}>
                      No agent contracts defined yet. Add one below or import from JSON or CSV.
                    </div>
                  )}
                  {contracts.map((c, i) => (
                    <div className="contractBox" key={i}>
                      <div className="fx col gap4" style={{ minWidth: 0 }}>
                        <div className="contractName">{c.name}</div>
                        <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>{c.description}</div>
                        <div className="muted" style={{ fontSize: 14 }}>
                          Latency guarantee: {c.latency_ms} ms · UCR guarantee: {c.ucr}
                        </div>
                      </div>
                      <div className="fx ac gap8" style={{ flex: "none" }}>
                        <button
                          className="wzBtn wzBtnSecondary wzBtnSmall"
                          onClick={() => patch({ editingIndex: i, gateError: "" })}
                          aria-label={`Edit contract ${c.name}`}
                        >
                          Edit
                        </button>
                        <button
                          className="wzBtn wzBtnSecondary wzBtnSmall"
                          onClick={() =>
                            setState((s) => ({
                              ...s,
                              contracts: s.contracts.filter((_, j) => j !== i),
                              editingIndex: -1,
                            }))
                          }
                          aria-label={`Remove contract ${c.name}`}
                        >
                          Remove
                        </button>
                      </div>
                    </div>
                  ))}
                  {contracts.length > 0 && <ContractExport contracts={contracts} />}
                </div>

                {editing ? (
                  <ContractManualEntry
                    initial={contracts[state.editingIndex]}
                    resetKey={state.editingIndex}
                    onSave={(c) =>
                      setState((s) => {
                        const next = s.contracts.slice();
                        next[s.editingIndex] = c;
                        return { ...s, contracts: next, editingIndex: -1 };
                      })
                    }
                    onCancel={() => patch({ editingIndex: -1 })}
                  />
                ) : (
                  <div className="fx col gap16">
                    <div className="fx" style={{ gap: 8 }}>
                      <button
                        className={"modeBtn" + (state.entryMode === "manual" ? " modeBtnActive" : "")}
                        onClick={() => patch({ entryMode: "manual" })}
                      >
                        Enter manually
                      </button>
                      <button
                        className={"modeBtn" + (state.entryMode === "import" ? " modeBtnActive" : "")}
                        onClick={() => patch({ entryMode: "import" })}
                      >
                        Import JSON
                      </button>
                      <button
                        className={"modeBtn" + (state.entryMode === "csv" ? " modeBtnActive" : "")}
                        onClick={() => patch({ entryMode: "csv" })}
                      >
                        Import CSV
                      </button>
                    </div>
                    {state.entryMode === "manual" && <ContractManualEntry onAdd={addContract} />}
                    {state.entryMode === "import" && <ContractJsonImport onAdd={addContract} />}
                    {state.entryMode === "csv" && <ContractCsvImport onAdd={addContract} />}
                  </div>
                )}

                <div className="noPrint">
                  <CommentsPanel key={`c4-${step}`} label={def.title} comments={stepComments} onAdd={addComment} />
                </div>
              </div>
            )}

            {step === 5 && (
              <div className="fx col" style={{ gap: 28, marginTop: 28 }}>
                <div className="fx col gap16">
                  <div className="sectionHeading">Review</div>
                  {summaryRows.map((r, i) => (
                    <div className="fx col gap4" key={i}>
                      <div className="sumLabel">{r.label}</div>
                      <div className="sumValue">{r.value}</div>
                    </div>
                  ))}
                </div>
                <PathDecision value={state.pathdecision} onChange={(full) => patch({ pathdecision: full })} />
                <div className="noPrint">
                  <CommentsPanel key={`c5-${step}`} label={def.title} comments={stepComments} onAdd={addComment} />
                </div>
              </div>
            )}

            {state.gateError !== "" && (
              <div className="err" style={{ marginTop: 24 }} role="alert">{state.gateError}</div>
            )}

            <div className="fx ac jb wzFooter noPrint" style={{ marginTop: 32 }}>
              <div>
                {step > 1 && (
                  <button className="wzBtn wzBtnSecondary" onClick={goBack}>Back</button>
                )}
              </div>
              <div className="fx ac gap12">
                {step < 5 ? (
                  <button className="wzBtn wzBtnPrimary" onClick={goNext} disabled={state.checking} aria-busy={state.checking}>
                    Continue to {DEFS[step].title}
                  </button>
                ) : (
                  <button className="wzBtn wzBtnPrimary" onClick={submit} disabled={state.checking} aria-busy={state.checking}>
                    Submit intake
                  </button>
                )}
              </div>
            </div>
          </div>
        )}

        {submitted && (
          <div
            className="card fx col ac gap16"
            style={{ padding: "64px 40px", textAlign: "center" }}
            data-screen-label="Intake submitted"
          >
            <div className="doneMark">✓</div>
            <div style={{ fontSize: 28, fontWeight: 400 }}>Intake submitted</div>
            <div className="muted" style={{ fontSize: 15, maxWidth: "52ch", lineHeight: 1.55 }}>
              All five checkpoints are complete. The intake:submitted event has been emitted for
              downstream handling.
            </div>
            {state.backendNote !== "" && (
              <div className="muted" style={{ fontSize: 14 }}>{state.backendNote}</div>
            )}
            <button className="wzBtn wzBtnSecondary" onClick={restart} style={{ marginTop: 8 }}>
              Start a new intake
            </button>
          </div>
        )}
      </div>
    </div>
  );
}
