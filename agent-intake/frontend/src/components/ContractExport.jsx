import { CURRENT_VERSION } from "../lib/contractSchema.js";

export default function ContractExport({ contracts, filename }) {
  const list = Array.isArray(contracts) ? contracts : [];
  const n = list.length;
  const countLine =
    n === 0
      ? "No contracts defined yet. Add at least one contract to enable export."
      : `${n} ${n === 1 ? "contract" : "contracts"} ready to export.`;

  const download = () => {
    const payload = { schema_version: CURRENT_VERSION, contracts: list };
    const date = new Date().toISOString().slice(0, 10);
    const name = filename ?? `agent-contracts-${date}.json`;
    const blob = new Blob([JSON.stringify(payload, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    URL.revokeObjectURL(url);
  };

  return (
    <div className="fx col gap12" style={{ maxWidth: 560 }}>
      <div className="muted" style={{ fontSize: 14, lineHeight: 1.5 }}>{countLine}</div>
      <div>
        {n > 0 ? (
          <button className="wzBtn wzBtnSecondary" onClick={download}>Download JSON</button>
        ) : (
          <button className="wzBtn wzBtnDisabled" disabled>Download JSON</button>
        )}
      </div>
    </div>
  );
}
