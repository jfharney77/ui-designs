#!/usr/bin/env python3
"""Scaffold a new Design Components widget: python3 new-widget.py MyWidget

Writes <Name>.dc.html next to this script with the project's canonical
skeleton (Dell base styles, embedded layout, prop-guarded logic class).
Refuses to overwrite an existing file. Registering the widget in
widget-registry.js is a deliberate manual step.
"""
import re
import sys
from pathlib import Path

TEMPLATE = """<!DOCTYPE html>
<html>
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <script src="./support.js"></script>
  </head>
  <body>
    <x-dc>
      <helmet data-dc-atomics>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin="anonymous" />
        <link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&amp;display=swap" rel="stylesheet" />
        <style>
          body{margin:0;background:#FFFFFF;color:#161616;font-family:"Roboto","Helvetica Neue",Arial,sans-serif}
          button,input,select,textarea{font-family:inherit}
          .muted{color:#636363}
          .btn{font-size:14px;font-weight:700;border-radius:2px;padding:12px 24px;cursor:pointer}
          .btnPrimary{background:#0672CB;color:#FFFFFF;border:1px solid #0672CB}
          .btnPrimary:hover{background:#0059A8;border-color:#0059A8}
        </style>
      </helmet>

      <div class="fx col gap16" style="max-width:560px">
        <div style="font-size:16px;font-weight:700">__NAME__</div>
        <div class="muted" style="font-size:14px">Replace this placeholder with the widget's content.</div>
      </div>
    </x-dc>

    <script
      type="text/x-dc"
      data-dc-script
      data-props='{}'
    >
      class Component extends DCLogic {
        constructor(props) {
          super(props);
          this.state = {};
        }
        renderVals() {
          const onchange = this.props.onchange ?? ((v) => console.info("__NAME__:change", v));
          return {
            onchange: onchange
          };
        }
      }
    </script>
  </body>
</html>
"""


def main():
    if len(sys.argv) != 2:
        print("usage: python3 new-widget.py <WidgetName>", file=sys.stderr)
        return 1
    name = sys.argv[1]
    if not re.fullmatch(r"[A-Z][A-Za-z0-9]*", name):
        print(f"invalid widget name {name!r}: use CamelCase letters and digits, starting uppercase", file=sys.stderr)
        return 1
    dest = Path(__file__).resolve().parent / f"{name}.dc.html"
    if dest.exists():
        print(f"refusing to overwrite existing file: {dest}", file=sys.stderr)
        return 1
    dest.write_text(TEMPLATE.replace("__NAME__", name))
    print(f"created {dest}")
    print("next: register it in widget-registry.js to surface it in the Widget Explorer")
    return 0


if __name__ == "__main__":
    sys.exit(main())
