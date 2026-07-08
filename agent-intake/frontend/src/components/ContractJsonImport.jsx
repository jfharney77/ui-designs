import { useRef, useState } from "react";
import { parseAny } from "../lib/contractSchema.js";

export default function ContractJsonImport({ onAdd }) {
  const [text, setText] = useState("");
  const [errors, setErrors] = useState([]);
  const [successMsg, setSuccessMsg] = useState("");
  const fileRef = useRef(null);

  const onFile = (e) => {
    const f = e.target.files && e.target.files[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = () => {
      setText(String(reader.result));
      setErrors([]);
      setSuccessMsg("");
    };
    reader.readAsText(f);
    e.target.value = "";
  };

  const validateImport = () => {
    let parsed;
    try {
      parsed = JSON.parse(text);
    } catch (ex) {
      setErrors(["Invalid JSON: " + ex.message]);
      setSuccessMsg("");
      return;
    }
    const result = parseAny(parsed);
    if (!result.ok) {
      setErrors(result.errors);
      setSuccessMsg("");
      return;
    }
    result.contracts.forEach((c) => onAdd?.(c));
    const n = result.contracts.length;
    let msg = n + (n === 1 ? " contract imported." : " contracts imported.");
    if (result.migrated)
      msg =
        n +
        (n === 1 ? " contract imported (upgraded from schema v" : " contracts imported (upgraded from schema v") +
        result.fromVersion +
        ").";
    setText("");
    setErrors([]);
    setSuccessMsg(msg);
  };

  return (
    <div className="fx col gap12" style={{ maxWidth: 560 }}>
      <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>
        Paste contract JSON below, or choose a .json file. A single contract object or an array
        of contracts is accepted. Files may also use a schema_version wrapper; version 1 is the
        latest supported.
      </div>
      <div>
        <button className="wzBtn wzBtnSecondary" onClick={() => fileRef.current?.click()}>
          Choose file
        </button>
        <input
          className="hiddenInput"
          type="file"
          accept=".json,application/json"
          ref={fileRef}
          onChange={onFile}
        />
      </div>
      <textarea
        className="codeBox"
        rows={8}
        placeholder='{"name": "...", "description": "...", "latency_ms": 500, "ucr": 0.95}'
        value={text}
        onChange={(e) => setText(e.target.value)}
      />
      <div>
        <button className="wzBtn wzBtnPrimary" onClick={validateImport}>Validate &amp; import</button>
      </div>
      {errors.length > 0 && (
        <div className="fx col gap4">
          {errors.map((err, i) => (
            <div className="err" key={i}>{err}</div>
          ))}
        </div>
      )}
      {successMsg !== "" && (
        <div className="muted" style={{ fontSize: 14 }}>{successMsg}</div>
      )}
    </div>
  );
}
