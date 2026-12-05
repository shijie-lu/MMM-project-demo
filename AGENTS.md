# Agent working agreement

- Owner: user. Product/research lead: ChatGPT. Implementation: Codex. GitHub is the shared source of truth.
- Minimize owner cognitive load. Make reversible decisions independently; escalate material scope, cost, security, or business tradeoffs.
- Read README.md and STATUS.md before work. Update STATUS.md after each task, including tests, blockers, decisions and next action.
- Do not invent research findings or model outputs. Clearly label synthetic data. Never imply observational MMM proves causality.
- Proposed stack: Python, PyMC-Marketing, Streamlit; verify compatibility and pin dependencies before implementation.
- Keep MVP small; no production integrations or automated ad spend changes without approval.
- Use branches and reviewable commits for implementation. Never overwrite unrelated local work or commit secrets.
- Include reproducible run instructions and tests. Report actual test outcomes, not assumed success.
- Do not begin feature implementation until product scope and acceptance criteria are recorded.

## Commit provenance
- ChatGPT-authored changes: prefix every commit subject with `[ChatGPT]` (including review/merge commits created by ChatGPT). Example: `[ChatGPT] Define Milestone 3 acceptance criteria`.
- Codex-authored changes: prefix every commit subject with `[Codex]`. Prefix PR titles with `[Codex]` as well. Example: `[Codex] Implement CSV data validation`.
- Owner-authored manual changes may use `[Owner]` or no prefix.
- These prefixes identify the responsible workflow, not a separately authenticated identity. Keep existing GitHub account attribution and do not rewrite earlier commits or change global Git identity. When squashing a Codex PR through ChatGPT, use `[ChatGPT] Merge [Codex] ...` to preserve both roles.
- Read the latest AGENTS.md from main at the beginning of every new task and apply these rules to subsequent commits; do not overwrite active uncommitted work.
