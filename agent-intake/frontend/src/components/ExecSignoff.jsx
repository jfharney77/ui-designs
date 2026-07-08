import { useState } from "react";

const DECISION_WORDS = {
  approve: "Approved",
  reject: "Rejected",
  "needs-changes": "Needs changes",
};

function computeApproved(approvals) {
  return (
    approvals.some((a) => a.decision === "approve") &&
    !approvals.some((a) => a.decision === "reject")
  );
}

export default function ExecSignoff({ value, onChange }) {
  const [approvals, setApprovals] = useState(() =>
    Array.isArray(value?.approvals) ? value.approvals : []
  );
  const [approver, setApprover] = useState("");
  const [title, setTitle] = useState("");
  const [decision, setDecision] = useState("");
  const [comment, setComment] = useState("");
  const [delegated, setDelegated] = useState(false);
  const [decidedBy, setDecidedBy] = useState("");
  const [delegationReason, setDelegationReason] = useState("");
  const [errors, setErrors] = useState([]);

  const emit = (list) =>
    onChange?.({ approvals: list, approved: computeApproved(list) });

  const remove = (i) => {
    const next = approvals.filter((_, j) => j !== i);
    setApprovals(next);
    emit(next);
  };

  const record = () => {
    const errs = [];
    const a = approver.trim();
    const t = title.trim();
    const c = comment.trim();
    const by = decidedBy.trim();
    const reason = delegationReason.trim();
    if (!a) errs.push("Approver is required.");
    if (!t) errs.push("Title is required.");
    if (!decision) errs.push("A decision is required.");
    if ((decision === "reject" || decision === "needs-changes") && !c)
      errs.push("A comment is required when the decision is Reject or Needs changes.");
    if (delegated && !by) errs.push("Delegate name is required when recording as a delegate.");
    if (delegated && !reason) errs.push("Delegation reason is required when recording as a delegate.");
    if (errs.length > 0) {
      setErrors(errs);
      return;
    }
    const entry = {
      approver: a,
      title: t,
      decision,
      comment: c,
      decided_at: new Date().toISOString(),
      delegated,
    };
    if (delegated) {
      entry.decided_by = by;
      entry.delegation_reason = reason;
    }
    const next = approvals.concat([entry]);
    setApprovals(next);
    setApprover("");
    setTitle("");
    setDecision("");
    setComment("");
    setDelegated(false);
    setDecidedBy("");
    setDelegationReason("");
    setErrors([]);
    emit(next);
  };

  const fmt = (iso) =>
    new Date(iso).toLocaleString("en-US", {
      day: "numeric",
      month: "short",
      year: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });

  return (
    <div className="fx col" style={{ gap: 28, maxWidth: 640 }}>
      <div className="fx col gap12">
        <div className="sectionHeading">Approvals recorded</div>
        {approvals.length === 0 && (
          <div className="muted" style={{ fontSize: 14 }}>
            No decisions recorded yet. At least one approval with no rejections is required.
          </div>
        )}
        {approvals.map((a, i) => (
          <div className="row" key={i}>
            <div className="fx col gap4" style={{ minWidth: 0 }}>
              <div className="who">{a.approver} — {a.title}</div>
              <div className="muted" style={{ fontSize: 14 }}>
                {DECISION_WORDS[a.decision]} on {fmt(a.decided_at)}
              </div>
              {a.comment && (
                <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>{a.comment}</div>
              )}
              {a.delegated && (
                <div className="muted" style={{ fontSize: 14 }}>
                  Recorded by {a.decided_by} on behalf of {a.approver} — {a.delegation_reason}
                </div>
              )}
            </div>
            <button className="wzBtn wzBtnSecondary wzBtnSmall" onClick={() => remove(i)}>
              Remove
            </button>
          </div>
        ))}
      </div>

      <div className="fx col gap16">
        <div>
          <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Approver</label>
          <input className="inp" value={approver} onChange={(e) => setApprover(e.target.value)} />
        </div>
        <div>
          <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Title</label>
          <input className="inp" value={title} onChange={(e) => setTitle(e.target.value)} />
        </div>
        <div>
          <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Decision</label>
          <select
            className="inp"
            style={{ maxWidth: 280 }}
            value={decision}
            onChange={(e) => setDecision(e.target.value)}
          >
            <option value="">Select a decision</option>
            <option value="approve">Approve</option>
            <option value="reject">Reject</option>
            <option value="needs-changes">Needs changes</option>
          </select>
        </div>
        <div>
          <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Comment</label>
          <textarea className="inp" rows={3} value={comment} onChange={(e) => setComment(e.target.value)} />
          <div className="muted" style={{ fontSize: 13, marginTop: 4 }}>
            Required when the decision is Reject or Needs changes.
          </div>
        </div>
        <label className="chkRow">
          <input
            type="checkbox"
            checked={delegated}
            onChange={(e) => {
              const on = e.target.checked;
              setDelegated(on);
              if (!on) {
                setDecidedBy("");
                setDelegationReason("");
              }
            }}
          />
          <span>Recorded by a delegate</span>
        </label>
        {delegated && (
          <div className="fx col gap16">
            <div>
              <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Delegate name</label>
              <input className="inp" value={decidedBy} onChange={(e) => setDecidedBy(e.target.value)} />
            </div>
            <div>
              <label className="lbl" style={{ display: "block", marginBottom: 6 }}>Delegation reason</label>
              <input
                className="inp"
                value={delegationReason}
                onChange={(e) => setDelegationReason(e.target.value)}
              />
            </div>
          </div>
        )}
        {errors.length > 0 && (
          <div className="fx col gap4">
            {errors.map((e, i) => (
              <div className="err" key={i}>{e}</div>
            ))}
          </div>
        )}
        <div>
          <button className="wzBtn wzBtnPrimary" onClick={record}>Record decision</button>
        </div>
      </div>
    </div>
  );
}
