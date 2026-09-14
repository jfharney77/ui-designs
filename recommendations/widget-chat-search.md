# Widget Chat Search

- **Status:** dropped
- **Depends on:** none
- **Built so far:** `.dc.html` prototype only; same reason as widget-gallery-previews.

## Summary
The Widget Explorer's search box gains an assistant mode: typing still filters the widget list instantly, and pressing Enter also asks the AI service for a suggestion, shown as one muted paragraph under the box. Users who describe a need in plain language get pointed toward the right widget.

## Problem
The search box's placeholder says "describe what you need," but it only does substring filtering. Descriptive queries ("I need to bring in contracts from a spreadsheet") match nothing.

## Proposed solution
Keep keystroke filtering unchanged. On Enter, POST the query to the AI backend's chat endpoint (`http://localhost:8600/api/ai/chat`, body `{messages: [{role: "user", content: <query>}]}`) and render the `reply` string as a suggestion paragraph beneath the search box. The reply is advisory only — it never alters the filter or the selection. When the service is unreachable or errors, degrade silently: no message, no error, filtering keeps working. A new Enter replaces the previous suggestion; clearing the query clears it.

## Inputs / Outputs
- Input: the search text on Enter.
- Output: `reply` (string) from the chat endpoint, rendered once; `source: "stub" | "model"` is ignored by the UI. Nothing persisted.

## UI
No new controls. The suggestion renders as one #636363 14px paragraph, max-width 64ch, directly under the search box. No spinner (a request that hasn't answered simply hasn't rendered), no pills, no borders.

## Implementation notes
`fetch` in the logic class with a short timeout via `AbortController`; all failure paths resolve to clearing the pending state. Non-streaming JSON per the AI service's implemented contract. The ai-backend answers deterministically without an API key (`source: "stub"`), so the feature is demoable offline-from-Anthropic but online-to-localhost; with the service down entirely the box is just a filter again.

## Effort
S — one fetch, one state field, one paragraph.
