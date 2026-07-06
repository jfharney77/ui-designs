"""Print-ready HTML record of an intake. Self-contained (inline styles only),
Dell styling rules: sans stack, structure via spacing and weight — no eyebrows,
decorative numbering, divider lines, pills, or serif fonts.

PDF upgrade path (documented, not implemented): render this same HTML with
headless Chromium on the server (`chrome --headless=new --print-to-pdf`) behind
GET /api/intakes/{id}/pdf, returning application/pdf as intake-<id>.pdf."""
import html


def _esc(value) -> str:
    return html.escape(str(value))


def render(intake: dict) -> str:
    contract_blocks = "".join(
        f"""
    <div style="border:1px solid #D2D2D2;border-radius:2px;padding:14pt 16pt;margin-top:10pt;page-break-inside:avoid">
      <div style="font-weight:700">{_esc(c["name"])}</div>
      <div style="color:#636363;margin-top:4pt">{_esc(c["description"])}</div>
      <div style="color:#636363;margin-top:4pt">Latency guarantee: {_esc(c["latency_ms"])} ms &#183; UCR guarantee: {_esc(c["ucr"])}</div>
    </div>"""
        for c in intake["contracts"]
    ) or '<div style="color:#636363;margin-top:10pt">No contracts recorded.</div>'

    audit_lines = "".join(
        f'<div style="color:#636363;margin-top:4pt">{_esc(e["at"])} &#8212; {_esc(e["actor"])} &#8212; {_esc(e["action"])}'
        + (f': {_esc(e["detail"])}' if e["detail"] else "") + "</div>"
        for e in intake.get("audit", [])
    )

    steps = ", ".join(_esc(s) for s in intake["steps"])

    return f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8" />
<title>Agent intake record {_esc(intake["id"])}</title>
</head>
<body style="margin:36pt;background:#FFFFFF;color:#161616;font-family:Roboto,'Helvetica Neue',Arial,sans-serif;font-size:12pt;line-height:1.5">
  <div style="font-size:22pt;font-weight:300">Agent intake record</div>
  <div style="color:#636363;margin-top:8pt">Intake {_esc(intake["id"])}</div>
  <div style="color:#636363">Submitted {_esc(intake["submitted_at"])} by {_esc(intake["submitted_by"])}</div>
  <div style="color:#636363">Status: {_esc(intake["status"])}</div>
  <div style="color:#636363">Checkpoints completed: {steps}</div>

  <div style="font-size:15pt;font-weight:700;margin-top:20pt">Agent contracts</div>
  {contract_blocks}

  <div style="font-size:15pt;font-weight:700;margin-top:20pt">History</div>
  {audit_lines}
</body>
</html>"""
