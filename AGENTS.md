# Agent working agreement

Owner = user; ChatGPT = product/research lead and reviewer; Codex = implementation and testing. GitHub committed main is the accepted release source of truth; for authorized v1.2.9 work use committed feature/v1.2.9 and its approved specification, not uncommitted local files.

## Start and scope

- Read latest AGENTS, README and STATUS before each task. Main v1.2 is accepted/frozen; v1.3 is deferred. Owner authorized v1.2.9 on feature/v1.2.9 (D022); M1 first, stop for review before M2. No out-of-scope feature work without explicit Owner approval.
- Minimize Owner cognitive load. Make reversible decisions independently; escalate material scope, cost, security or business tradeoffs.
- Keep prototype small. No production integration or automated spend without approval. Do not invent evidence or imply observational MMM proves causality. Label synthetic data.
- Preserve pinned Python/PyMC-Marketing/Streamlit environment, verify compatibility before changing dependencies. Keep private data/secrets out of Git and shared caches.

## Implementation and review

Use branches and reviewable commits/PRs; never overwrite unrelated work. Codex runs reproducible checks, reports actual results/limitations, updates STATUS and relevant docs; ChatGPT reviews scope/evidence before merge. Do not claim independent execution unless done. Owner confirms product acceptance. See [technical reference](docs/technical-reference.md) and [v1.2.9 plan and deferred v1.3 handoff](docs/mvp-v1.3-planning.md).

## Provenance and decisions

- Prefix ChatGPT commits (including merges) with `[ChatGPT]`; Codex commits and PR titles with `[Codex]`; Owner manual work may use `[Owner]` or no prefix. Squashing a Codex PR through ChatGPT: `[ChatGPT] Merge [Codex] ...`.
- Prefixes identify workflow, not separately authenticated identities. Preserve existing GitHub attribution; do not rewrite commits or global Git identity.
- DECISIONS.md is append-only for material choices: unique IDs against latest main, alternatives, tradeoffs, actual evidence and revisit triggers. Superseding choices cite older IDs; reconcile concurrent entries without losing history. ChatGPT records product decisions; Codex records substantive engineering tradeoffs before PR. Routine fixes belong in PR/STATUS; Owner need not maintain logs. Keep documentation focused on this independent project; exclude unrelated personal or third-party context.

