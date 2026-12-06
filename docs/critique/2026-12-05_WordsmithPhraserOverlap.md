# Critique Ledger: Wordsmith And Phraser Overlap

- Goal: Decide whether the roster needs both the wordsmith and phraser agents, and converge on the best structure.
- Started: 2026-12-05
- Branch: main
- Lens set: correctness, maintainability, product, cost

## Findings

- C-20261205-01 | 2026-12-05 | correctness | high | high | addressed | Wordsmith did line-level riff work despite ceding that lane to phraser | agents/roles/wordsmith.md:35 /Users/e/.local/share/opencode/opencode.db
  - rebuttal | addressed | agents/roles/wordsmith.md:35 | Stands. Ses_dfa510e returned a ranked five-line list, not a redirect. Wordsmith did phraser's lane in three riff sessions.
- C-20261205-02 | 2026-12-05 | correctness | medium | high | rejected | Chief routes drafted lines to wordsmith, wordsmith routes ranked lines to phraser, line requests have two owners | agents/roles/chief.md:64 agents/roles/wordsmith.md:35
  - rebuttal | rejected | agents/roles/chief.md:64 agents/roles/wordsmith.md:35 | Falls. Chief sends from-intent drafts to wordsmith and existing-line alternatives to phraser. Riffs were misroutes.
- C-20261205-03 | 2026-12-05 | correctness | high | high | addressed | Phraser's handoff leaves "Critique funeral reply draft" unowned, wordsmith drafts and phraser offers lines | agents/roles/phraser.md:37 agents/roles/wordsmith.md:35
  - rebuttal | addressed | agents/roles/phraser.md:37 agents/roles/wordsmith.md:35 | Stands. A session asked for a critique plus three tightened variants of a draft. Phraser improvised it. Neither contract owns critique.
- C-20261205-04 | 2026-12-05 | maintainability | medium | high | addressed | reasoningEffort is baked, wordsmith high and phraser low, so a merged role must run both at one effort | agents/roles/wordsmith.md:5 agents/roles/phraser.md:5
  - rebuttal | addressed | agents/roles/wordsmith.md:5 agents/roles/phraser.md:5 agents/roles/phraser.md:15 | Stands. Frontmatter pins high vs low, so a merged role must pick one. Phraser body says high effort, a contradiction.
- C-20261205-05 | 2026-12-05 | maintainability | low | high | addressed | Pair surface is 10 of 85 budget files. Merging to 13 roles edits the install test literal and role count | scripts/test_install.py:75 scripts/test_doc_budget.py:48
  - rebuttal | addressed | scripts/test_install.py:75 scripts/test_doc_budget.py:48 | Stands but misattributes. 10 of 85 confirmed. Only test_install.py:75 has the 14 literal. test_doc_budget.py:48 is dynamic.
- C-20261205-06 | 2026-12-05 | maintainability | low | high | addressed | Baseline keeps a phraser-ds+glm.md entry for the retired profile, so 5 generated lines cover 4 live files | scripts/markdown-semicolon-baseline.txt:28
  - rebuttal | addressed | scripts/markdown-semicolon-baseline.txt:28 | Stands. phraser-ds+glm.md is absent from agents/generated yet still baselined, so five entries cover four live files. Cleanup is independent of merging.
- C-20261205-07 | 2026-12-05 | product | high | high | addressed | Wordsmith ran mostly line-level copy and riffs, phraser took a draft critique, so the split is not how users file work | /Users/e/.local/share/opencode/opencode.db
  - rebuttal | addressed | `sqlite3 -readonly ~/.local/share/opencode/opencode.db "select title from session where agent='wordsmith-go'"` | Stands. 9 of 18 are ranked line or copy options. Copy-flavor outputs use phraser's top pick shape.
- C-20261205-08 | 2026-12-05 | product | medium | high | rejected | Defaults flip: wordsmith asks first, phraser asks nothing and reroutes long passages, short drafts bounce | agents/roles/wordsmith.md:32 agents/roles/phraser.md:37
  - rebuttal | rejected | agents/roles/wordsmith.md:32 agents/roles/phraser.md:37 | Falls. Defaults follow different inputs: wordsmith drafts from intent and asks facts, phraser works supplied text. The short-draft gap is scope.
- C-20261205-09 | 2026-12-05 | product | low | high | addressed | Only 1 parent session in two months used both roles, so no observed need for a two-agent handoff | /Users/e/.local/share/opencode/opencode.db
  - rebuttal | addressed | `sqlite3 -readonly ~/.local/share/opencode/opencode.db "select agent from session where parent_id='ses_dfbbc36c0ffeGFVq1tnh60efXl'"` | Stands. The only both-role parent used parallel riffs, not a handoff.
- C-20261205-10 | 2026-12-05 | cost | high | high | addressed | No roster cost case: phraser repin to Kimi saves 21.7 points, merged Kimi is 2.0, deleting wordsmith saves 1.3 | docs/handoffs/2026-12-05_model-tier-recommendation.md:159
  - rebuttal | addressed | docs/handoffs/2026-12-05_model-tier-recommendation.md:159 | Stands. Additive best case 2.04 equals both, so merging saves no allowance. The 21.7 saving is the Gemini repin.
- C-20261205-11 | 2026-12-05 | cost | low | medium | addressed | Most wordsmith sessions were line-level. Moving them to low-effort phraser saves about 0.3 points | agents/roles/wordsmith.md:5
  - rebuttal | addressed | agents/roles/wordsmith.md:5 | Stands after C-10's Kimi repin. Under the current Gemini phraser pin, moving line work raises cost. The 0.3 saving is 0.5 percent of monthly use.
- C-20261205-12 | 2026-12-05 | cost | low | high | rejected | Phraser covers short copy but not drafts: its contract sends passages over a couple of sentences to wordsmith, so the 3 drafts have no cheaper lane | agents/roles/phraser.md:37
  - rebuttal | rejected | agents/roles/phraser.md:37 | Falls. The three drafts sit on wordsmith, the cheapest trust seat at 1.34 points for all 18 sessions. Phraser's Gemini pin costs more.
- C-20261205-13 | 2026-12-05 | maintainability | medium | high | addressed | Phraser stays: delete or rename breaks 14 sessions, 4 generated files, 4 pins, install | agents/roles/phraser.md:2 /Users/e/.local/share/opencode/opencode.db
  - rebuttal | addressed | agents/roles/phraser.md:2 agents/roles/wordsmith.md:2 | User accepted keeping both. Routing example and C-14/C-15 cleanup applied.
- C-20261205-14 | 2026-12-05 | maintainability | low | medium | addressed | Delete phraser.md:37 passage exceptions: no session exercises them, only unobserved point-at-a-line or condense-to-a-line cases break | agents/roles/phraser.md:37
  - rebuttal | addressed | agents/roles/phraser.md:37 | Applied. Passage exceptions removed, list-of-lines rule retained.
- C-20261205-15 | 2026-12-05 | maintainability | low | high | addressed | Delete phraser.md:15 high-effort line and stale baseline entry. Regen 4 files. Nothing breaks | agents/roles/phraser.md:15 scripts/markdown-semicolon-baseline.txt:28
  - rebuttal | addressed | agents/roles/phraser.md:15 scripts/markdown-semicolon-baseline.txt | Applied. Effort line corrected, stale entry removed, 4 phraser files regenerated.
