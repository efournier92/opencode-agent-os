// Copies an engineered prompt to the clipboard when `/engineer-prompt` finishes.
//
// The command used to ask the model to run pbcopy itself. That is a best-effort
// instruction: a model can print the prompt and end the turn without copying.
// This plugin makes the copy deterministic. It arms on the engineer-prompt
// command, then on session.idle copies the last assistant text part, which the
// command requires to be the prompt and nothing else. The model never has to
// run a clipboard command.
import { spawnSync } from "node:child_process";

const COMMAND = "engineer-prompt";

// sessionID set while an engineer-prompt run is still in flight.
const armed = new Set();

// Override for tests and unusual desktops, e.g. OPENCODE_CLIPBOARD="tee /tmp/x".
function clipboardCandidates() {
  const override = process.env.OPENCODE_CLIPBOARD;
  if (override) return [override.split(/\s+/).filter(Boolean)];
  if (process.platform === "darwin") return [["pbcopy"]];
  if (process.platform === "win32") return [["clip"]];
  return [
    ["wl-copy"],
    ["xclip", "-selection", "clipboard"],
    ["xsel", "--clipboard", "--input"],
  ];
}

function copyText(text) {
  for (const [cmd, ...args] of clipboardCandidates()) {
    const result = spawnSync(cmd, args, { input: text });
    if (!result.error && result.status === 0) return true;
  }
  return false;
}

// A message that asks the user a question is not the final prompt, so the run
// stays armed. The last text part is the deliverable; earlier parts may hold
// setup notes.
function promptFrom(message) {
  const parts = message?.parts ?? [];
  const waiting = parts.some((part) => part.type === "tool" && part.tool === "question");
  if (waiting) return null;
  const texts = parts.filter(
    (part) => part.type === "text" && !part.synthetic && part.text?.trim(),
  );
  return texts.length ? texts[texts.length - 1].text.trimEnd() : null;
}

const HEADING = /^\s*# Engineer Prompt\b/m;

export const ClipboardOnIdle = async ({ client }) => ({
  "command.execute.before": async (input) => {
    if (input?.command === COMMAND) armed.add(input.sessionID);
  },
  // The command template opens with this heading. Matching it arms even if the
  // command events are not delivered, and disarms nothing else.
  "chat.message": async (input, output) => {
    const body = (output?.parts ?? [])
      .map((part) => (typeof part.text === "string" ? part.text : ""))
      .join("\n");
    if (HEADING.test(body)) armed.add(input.sessionID);
  },
  event: async ({ event }) => {
    if (event.type === "command.executed") {
      if (event.properties?.name === COMMAND) armed.add(event.properties.sessionID);
      return;
    }
    // Accept both idle signals so a version that sends only one still copies.
    const idle =
      event.type === "session.idle" ||
      (event.type === "session.status" && event.properties?.status?.type === "idle");
    if (!idle) return;
    const sessionID = event.properties?.sessionID;
    if (!sessionID || !armed.has(sessionID)) return;

    let message;
    try {
      const { data } = await client.session.messages({
        path: { id: sessionID },
        query: { limit: 4 },
      });
      message = [...(data ?? [])].reverse().find((entry) => entry?.info?.role === "assistant");
    } catch {
      return;
    }

    const prompt = promptFrom(message);
    if (prompt === null) return;
    armed.delete(sessionID);
    copyText(prompt);
  },
});
