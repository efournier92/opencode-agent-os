#!/usr/bin/env python3
"""Tests for plugins/clipboard-on-idle.js. Run with:

    python3 -m unittest scripts/test_clipboard_on_idle.py
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

SRC = Path(__file__).resolve().parent.parent / "plugins" / "clipboard-on-idle.js"
NODE = shutil.which("node")

DRIVER = """
import { ClipboardOnIdle } from %r;
const [batches, steps] = JSON.parse(process.argv[1]);
let call = 0;
const client = { session: { messages: async () => ({ data: batches[Math.min(call++, batches.length - 1)] }) } };
const hooks = await ClipboardOnIdle({ client });
for (const step of steps) {
  if (step.hook === "before") await hooks["command.execute.before"](step.input);
  else if (step.hook === "chat") await hooks["chat.message"](step.input, { parts: [{ type: "text", text: step.text }] });
  else await hooks.event({ event: step.event });
}
"""


def assistant(*parts):
    return {"info": {"role": "assistant"}, "parts": list(parts)}


def text(value):
    return {"type": "text", "text": value}


def question():
    return {"type": "tool", "tool": "question"}


@unittest.skipUnless(NODE, "node not installed")
class TestClipboardOnIdle(unittest.TestCase):
    def run_driver(self, batches, steps):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "clip.txt"
            env = dict(os.environ, OPENCODE_CLIPBOARD=f"tee {out}")
            subprocess.run(
                [
                    NODE,
                    "--input-type=module",
                    "-e",
                    DRIVER % SRC.as_uri(),
                    json.dumps([batches, steps]),
                ],
                capture_output=True,
                text=True,
                check=True,
                env=env,
            )
            return out.read_text() if out.exists() else None

    def engineer(self, session="s1"):
        return [{"hook": "before", "input": {"command": "engineer-prompt", "sessionID": session}}]

    def idle(self, session="s1"):
        return {"hook": "event", "event": {"type": "session.idle", "properties": {"sessionID": session}}}

    def test_copies_last_text_part(self):
        batches = [[assistant(text("Route this to create-spec."), text("THE PROMPT"))]]
        copied = self.run_driver(batches, self.engineer() + [self.idle()])
        self.assertEqual(copied, "THE PROMPT")

    def test_ignores_other_commands(self):
        batches = [[assistant(text("THE PROMPT"))]]
        steps = [{"hook": "before", "input": {"command": "fix-bug", "sessionID": "s1"}}]
        copied = self.run_driver(batches, steps + [self.idle()])
        self.assertIsNone(copied)

    def test_accepts_status_idle(self):
        batches = [[assistant(text("THE PROMPT"))]]
        step = {"hook": "event", "event": {"type": "session.status", "properties": {"sessionID": "s1", "status": {"type": "idle"}}}}
        copied = self.run_driver(batches, self.engineer() + [step])
        self.assertEqual(copied, "THE PROMPT")

    def test_arms_from_the_command_template(self):
        batches = [[assistant(text("THE PROMPT"))]]
        steps = [{"hook": "chat", "input": {"sessionID": "s1"}, "text": "# Engineer Prompt\n\nTurn x into a prompt."}]
        copied = self.run_driver(batches, steps + [self.idle()])
        self.assertEqual(copied, "THE PROMPT")

    def test_waits_out_a_question(self):
        batches = [[assistant(question(), text("Which destination?"))], [assistant(text("THE PROMPT"))]]
        copied = self.run_driver(batches, self.engineer() + [self.idle(), self.idle()])
        self.assertEqual(copied, "THE PROMPT")


if __name__ == "__main__":
    unittest.main()
