import { useState } from "react";

// Comments for the active step. Seeded once from `comments`; reports new
// entries up via onAdd. Re-mounted per step by the parent via a key.
export default function CommentsPanel({ label = "", comments, onAdd }) {
  const [local, setLocal] = useState(() =>
    Array.isArray(comments) ? comments.slice() : []
  );
  const [fAuthor, setAuthor] = useState("");
  const [fText, setText] = useState("");
  const [errors, setErrors] = useState([]);

  const add = () => {
    const errs = [];
    if (fAuthor.trim() === "") errs.push("Your name is required.");
    if (fText.trim() === "") errs.push("A comment is required.");
    if (errs.length > 0) {
      setErrors(errs);
      return;
    }
    const entry = {
      author: fAuthor.trim(),
      text: fText.trim(),
      created_at: new Date().toISOString(),
    };
    onAdd?.(entry);
    setLocal(local.concat([entry]));
    setText("");
    setErrors([]);
  };

  return (
    <div className="fx col" style={{ gap: 20, maxWidth: 640 }}>
      <div className="sectionHeading">{label ? `Comments — ${label}` : "Comments"}</div>
      {local.length > 0 ? (
        <div className="fx col gap16">
          {local.map((c, i) => (
            <div className="fx col gap4" key={i}>
              <div className="fx ac gap8">
                <div style={{ fontSize: 14, fontWeight: 700 }}>{c.author}</div>
                <div className="muted" style={{ fontSize: 13 }}>
                  {c.created_at ? new Date(c.created_at).toLocaleString() : ""}
                </div>
              </div>
              <div style={{ fontSize: 14, lineHeight: 1.5 }}>{c.text}</div>
            </div>
          ))}
        </div>
      ) : (
        <div className="muted" style={{ fontSize: 14 }}>No comments yet.</div>
      )}
      <div className="fx col" style={{ gap: 14 }}>
        <div className="fx col gap8">
          <div className="lbl">Your name</div>
          <input className="field" type="text" value={fAuthor} onChange={(e) => setAuthor(e.target.value)} />
        </div>
        <div className="fx col gap8">
          <div className="lbl">Comment</div>
          <textarea className="field" rows={3} value={fText} onChange={(e) => setText(e.target.value)} />
        </div>
        {errors.map((err, i) => (
          <div className="err" key={i}>{err}</div>
        ))}
        <div>
          <button className="wzBtn wzBtnPrimary" onClick={add}>Add comment</button>
        </div>
      </div>
    </div>
  );
}
