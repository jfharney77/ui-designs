---
name: dell-support-style
description: >
  Apply the Dell Technologies Support look and feel to any UI you build. Use this
  skill whenever the user asks for screens, pages, forms, wizards, dashboards, or
  components that should match Dell Support styling — flat white surfaces, Dell blue
  accents, Roboto type, small 2px radii, no shadows. Carries the exact color, type,
  spacing, and component tokens plus ready-to-use recipes.
---

# Dell Support Style

A design skill for producing UI that matches **Dell Technologies Support**: clean,
flat, enterprise, information-dense but calm. When this skill is active, build every
screen from the tokens and recipes below. Do not invent new colors, radii, or shadows.

## Voice of the system
- **Flat, not glossy.** No box-shadows, no gradients, no glassmorphism. Depth comes
  from 1px `#D2D2D2` borders and the `#F5F6F7` page canvas behind white cards.
- **Small radii.** `2px` on every control (buttons, inputs, chips, rows). `4px` on
  cards. Never pills, never large rounding.
- **One accent.** Dell blue `#0672CB` carries all emphasis: primary actions, active
  states, selection, links. Everything else is ink, muted gray, or border gray.
- **Roboto, light at large sizes.** Big titles are weight 300; labels and buttons are
  weight 700. Body copy is capped around `64ch`.
- **Restraint.** No decorative icons or stat-slop. Whitespace and typographic weight
  do the work.

## Tokens

### Color
```
--dell-blue:        #0672CB   /* primary buttons, active state, links, accents  */
--dell-blue-hover:  #0059A8   /* primary hover, link hover                      */
--dell-blue-tint:   #EBF5FC   /* selected/done bg, secondary-button hover       */
--ink:              #161616   /* primary text                                   */
--muted:            #636363   /* secondary text, placeholders, meta             */
--border:           #D2D2D2   /* all 1px borders & dividers                     */
--surface:          #FFFFFF   /* cards, header, inputs                          */
--page-bg:          #F5F6F7   /* app canvas behind cards                        */
--error:            #CE1126   /* validation & error text                        */
--on-primary:       #FFFFFF   /* text on Dell-blue buttons                      */
```

### Type
```
font-family: "Roboto", "Helvetica Neue", Arial, sans-serif;   /* weights 300/400/500/700 */

Page title      40px / 300 / lh 1.2     (30px at ≤760px)
Card/step title 28px / 400 / lh 1.25
Section heading 16px / 700
Field label     14px / 700 / --ink
Body            15–16px / 400 / lh ~1.5 / --muted for descriptions
Controls        14px / 400
Button          14px / 700   (small: 13px)
Meta/fine       14px / --muted
Body copy width max 64ch
```
Load Roboto:
`<link href="https://fonts.googleapis.com/css2?family=Roboto:wght@300;400;500;700&display=swap" rel="stylesheet">`

### Spacing & layout
```
Content column   width: min(960px, 92vw); margin: 0 auto
Header inner      width: min(1180px, 94vw); height 56px
Card padding      40px  (20px at ≤760px)
Section padding   48px 0 (intro) · 32px 0 80px (content)
Block rhythm      28–32px between groups; small gaps 8 / 12 / 16px
Breakpoint        single @media (max-width:760px)
```

### Radius / border / shadow
```
radius: 2px controls · 4px cards
border: 1px #D2D2D2 default · 1px #0672CB active/selected
shadow: none — ever
```

## Component recipes (CSS)

```css
body { margin:0; background:#FFFFFF; color:#161616;
       font-family:"Roboto","Helvetica Neue",Arial,sans-serif; }

/* Buttons */
.btn        { font:700 14px/1 inherit; border-radius:2px; padding:12px 24px; cursor:pointer; }
.btn-sm     { font-size:13px; padding:8px 16px; }
.btn-primary{ background:#0672CB; color:#FFF; border:1px solid #0672CB; }
.btn-primary:hover   { background:#0059A8; border-color:#0059A8; }
.btn-secondary       { background:#FFF; color:#0672CB; border:1px solid #0672CB; }
.btn-secondary:hover { background:#EBF5FC; }

/* Inputs */
.input, .select { border:1px solid #D2D2D2; border-radius:2px; padding:10px 12px;
                  font-size:14px; background:#FFF; color:#161616; }
.select         { max-width:420px; }

/* Card */
.card { background:#FFF; border:1px solid #D2D2D2; border-radius:4px; }

/* Step chip / tracker */
.step        { flex:1 1 0; display:flex; align-items:center; justify-content:center;
               gap:8px; min-height:48px; padding:8px 12px; border:1px solid #D2D2D2;
               border-radius:2px; background:#FFF; font-size:14px; color:#636363;
               text-align:center; }
.step.active { border-color:#0672CB; color:#0672CB; font-weight:700; }
.step.done   { border-color:#0672CB; background:#EBF5FC; color:#0672CB; }  /* prefix a ✓ */

/* Labels & text */
.field-label { font-size:14px; font-weight:700; color:#161616; }
.muted       { color:#636363; }
.error       { color:#CE1126; font-size:14px; }
.page-title  { font-size:40px; font-weight:300; line-height:1.2; }
.step-title  { font-size:28px; font-weight:400; line-height:1.25; }

/* Success badge */
.done-mark   { width:56px; height:56px; border-radius:50%; background:#0672CB;
               color:#FFF; display:flex; align-items:center; justify-content:center;
               font-size:26px; }
```

### Header pattern
A 56px white bar with a 1px bottom border: brand mark (height ~28px) + text nav
(`Products / Solutions / Services / Support`, active item blue + bold) on the left,
a muted `Sign In` on the right. Hide nav below 760px.

### Page skeleton
```
[white header bar]
[white intro band: page-title (300) + muted subtitle]
[#F5F6F7 canvas]
   [optional step tracker: row of equal .step chips]
   [.card with 40px padding: title, body, footer of .btn actions]
```

## Print
Provide `@media print`: hide chrome and buttons (`.no-print{display:none}`), flatten
card borders, force white background, black text.

## Rules
- Use the tokens verbatim; if you need a shade not listed, derive it in `oklch` from
  `#0672CB` rather than inventing an unrelated color.
- Emphasis = weight + Dell blue, never shadow or a second accent color.
- Keep radii at 2px/4px and borders at 1px `#D2D2D2`.
- Selected/active/done states always read as blue border (+ `#EBF5FC` fill when "done").
- No emoji except a plain `✓` for completion.
- Do **not** ship the Dell wordmark or brand unless the user is authorized to use it —
  swap in the target org's brand asset by default.
