# Intake Chat Assistant

- **Status:** later
- **Depends on:** none
- **Built so far:** backend only: `POST /api/ai/chat`. Missing: the React panel; prototype in `design_reference/ChatAssistant.dc.html`.

## Summary
A chat panel inside the intake wizard that interviews the user about their idea and drafts step content — problem statement, opportunity, and use case text — which the user can accept into the active step's form with one click. It turns a blank-page exercise into a guided conversation.

## Problem
Steps 1 (Ideate) and 2 (Assess & Align) are free-form today. Users facing an empty panel either under-describe the idea (hurting every downstream checkpoint) or stall. There is no in-product help for articulating a proposal, and quality varies wildly between submitters.

## Proposed solution
- A collapsible chat panel docked to the right of the step card, available on steps 1 and 2.
- The assistant opens with one targeted question derived from the current step ("What problem does this agent solve, and for whom?"), then asks follow-ups based on answers — scope, affected users, why an agent rather than a script or a form.
- After enough signal (typically 3–5 turns), the assistant produces a draft block for the current step. The draft renders in the chat with an "Accept into step" button; accepting copies it into the step's form field, where the user can still edit it. Nothing is written to intake state without an explicit accept.
- The model runs behind a thin backend proxy (`POST /api/assistant/chat`); the browser never holds an API key. The proxy injects a system prompt describing the intake process, the current step, and the drafting format, and forwards the conversation.
- Conversation state lives in browser memory only; the proxy is stateless (full message history sent each call).

## Inputs / Outputs
- Request: `{ step: 1|2, messages: [{role, content}], intakeDraft: { ideate?: string, assess?: string } }`.
- Response: `{ reply: string, draft?: { target: "ideate"|"assess", text: string } }` — `draft` present only when the model decides it has enough to propose one.
- Accepted drafts land in the intake component's state (`state.stepContent.ideate` / `.assess`) and ride through unchanged into the `intake:submitted` event detail alongside contracts.

## UI
- A "Draft with assistant" secondary button (white, 1px #0672CB border, blue bold text, 2px radius) in the step card opens the panel.
- Panel: flat white, 1px #D2D2D2 border, 4px radius. User and assistant turns are plain left-aligned paragraphs separated by whitespace, distinguished by a bold "You" / "Assistant" label line — no bubbles, no background tints.
- Draft proposals appear as a bordered box (1px #D2D2D2) containing the text plus two buttons: "Accept into step" (solid #0672CB primary) and "Revise" (secondary), which sends a canned "please revise" turn.
- Input: single-line text field (1px #D2D2D2, 2px radius) with a solid blue "Send" button. Roboto sans throughout; no icons, pills, or divider lines.

## Implementation notes
- Model: `claude-sonnet-5` — interactive drafting quality matters more than cost here; turns are short (<1k tokens typical), so per-conversation cost stays low.
- Latency: stream the reply through the proxy (SSE) so first tokens appear <1s; the draft block is parsed from a fenced section in the final message.
- Failure handling: if the proxy errors or times out (8s), the panel shows one plain red (#CE1126) line — "Assistant unavailable. You can fill in this step manually." — and the form remains fully usable; the feature is purely additive.
- Privacy: intake text is business-sensitive; the proxy logs request metadata only (timestamps, token counts), never message bodies, and calls the API with data-retention-off headers where available.

## Effort
M — the chat UI and accept flow are straightforward, but this introduces the project's first backend service (proxy + streaming), which sets up infrastructure the other AI specs reuse.
