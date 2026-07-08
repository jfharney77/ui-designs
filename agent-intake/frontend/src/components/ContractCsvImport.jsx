import { useRef, useState } from "react";
import { validate, migrate } from "../lib/contractSchema.js";

// RFC-4180-ish CSV parser: handles quotes, escaped quotes, CRLF.
function parseCsv(text) {
  const rows = [];
  let row = [];
  let field = "";
  let inQuotes = false;
  let i = 0;
  while (i < text.length) {
    const ch = text[i];
    if (inQuotes) {
      if (ch === '"') {
        if (text[i + 1] === '"') { field += '"'; i += 2; continue; }
        inQuotes = false; i += 1; continue;
      }
      field += ch; i += 1; continue;
    }
    if (ch === '"') { inQuotes = true; i += 1; continue; }
    if (ch === ",") { row.push(field); field = ""; i += 1; continue; }
    if (ch === "\r") { i += 1; continue; }
    if (ch === "\n") { row.push(field); rows.push(row); row = []; field = ""; i += 1; continue; }
    field += ch; i += 1;
  }
  row.push(field);
  rows.push(row);
  return rows.filter((r) => !(r.length === 1 && r[0].trim() === ""));
}

export default function ContractCsvImport({ onAdd }) {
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
    const rows = parseCsv(text);
    if (rows.length === 0) {
      setErrors(["No CSV content to import."]);
      setSuccessMsg("");
      return;
    }
    const required = ["name", "description", "latency_ms", "ucr"];
    const header = rows[0].map((h) => h.trim().toLowerCase());
    const colIndex = {};
    required.forEach((name) => { colIndex[name] = header.indexOf(name); });
    const missing = required.filter((name) => colIndex[name] === -1);
    if (missing.length > 0) {
      setErrors([
        "Missing required column" +
          (missing.length === 1 ? "" : "s") +
          ": " +
          missing.join(", ") +
          ". The header row must contain name, description, latency_ms, ucr.",
      ]);
      setSuccessMsg("");
      return;
    }
    const dataRows = rows.slice(1);
    if (dataRows.length === 0) {
      setErrors(["The CSV contains a header but no data rows."]);
      setSuccessMsg("");
      return;
    }
    const contracts = [];
    let allErrs = [];
    dataRows.forEach((r, i) => {
      const label = "Row " + (i + 1) + ": ";
      const rawLatency = (r[colIndex.latency_ms] ?? "").trim();
      const rawUcr = (r[colIndex.ucr] ?? "").trim();
      const rowErrs = [];
      if (rawLatency === "") rowErrs.push(label + "latency_ms is required");
      if (rawUcr === "") rowErrs.push(label + "ucr is required");
      const candidate = {
        name: (r[colIndex.name] ?? "").trim(),
        description: (r[colIndex.description] ?? "").trim(),
        latency_ms: Number(rawLatency),
        ucr: Number(rawUcr),
      };
      if (rowErrs.length === 0) {
        validate(candidate).forEach((msg) => rowErrs.push(label + msg));
      }
      allErrs = allErrs.concat(rowErrs);
      contracts.push(candidate);
    });
    if (allErrs.length > 0) {
      setErrors(allErrs);
      setSuccessMsg("");
      return;
    }
    contracts.forEach((c) => onAdd?.(migrate(c, 1)));
    setText("");
    setErrors([]);
    setSuccessMsg(
      contracts.length + (contracts.length === 1 ? " contract imported." : " contracts imported.")
    );
  };

  return (
    <div className="fx col gap12" style={{ maxWidth: 560 }}>
      <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>
        Paste CSV below, or choose a .csv file. The header row must contain name, description,
        latency_ms, and ucr in any order; extra columns are ignored.
      </div>
      <div>
        <button className="wzBtn wzBtnSecondary" onClick={() => fileRef.current?.click()}>
          Choose file
        </button>
        <input
          className="hiddenInput"
          type="file"
          accept=".csv,text/csv"
          ref={fileRef}
          onChange={onFile}
        />
      </div>
      <textarea
        className="codeBox"
        rows={8}
        placeholder={"name,description,latency_ms,ucr\nOrder Triage Agent,Routes inbound requests to the right queue,800,0.97"}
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
