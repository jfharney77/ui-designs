# Widget Scaffold CLI

- **Status:** dropped
- **Depends on:** none
- **Built so far:** `design_reference/new-widget.py` exists, but it generates `.dc.html` files the app no longer uses.

## Summary
A small command-line script, `agent-intake/new-widget.py`, generates a new widget file with the project's canonical Design Components skeleton: `python3 new-widget.py MyWidget` creates `MyWidget.dc.html` ready to render and to register in the Widget Explorer.

## Problem
Every new widget starts by hand-copying an existing component and stripping it — error-prone (stale styles, forgotten prop guards, non-canonical HTML) and slow. The DC file shape has several easy-to-miss requirements (helmet placement, logic class name, lowercase prop guards).

## Proposed solution
A dependency-free Python script that takes one argument, the widget name (CamelCase letters and digits, starting with an uppercase letter), and writes `<Name>.dc.html` into its own directory with: the standard head loading `./support.js`; a helmet with the Dell base styles (Roboto sans body, form-control font inheritance, muted class); a minimal embedded-layout body with one placeholder heading; and a `Component` logic class whose `renderVals()` guards one example lowercase prop (`onchange`) with a `console.info` fallback. The script refuses to overwrite an existing file and exits non-zero with a clear message.

## Inputs / Outputs
- Input: the widget name argument.
- Output: `<Name>.dc.html` in the script's directory; exit code 0 on success, 1 on invalid name or existing file. Nothing else touched — registering the widget in `widget-registry.js` remains a deliberate manual step.

## UI
None (CLI). The generated file follows all project styling rules so its first render is already conformant.

## Implementation notes
Plain `sys.argv` handling, a validated name regex (`[A-Z][A-Za-z0-9]*`), and a single template string. The template must stay in sync with project conventions by being regenerated from this script only — don't fork the skeleton elsewhere. The generated component renders standalone (prop guards) so `new-widget.py Foo && serve && screenshot` works immediately.

## Effort
S — one small script, no dependencies.
