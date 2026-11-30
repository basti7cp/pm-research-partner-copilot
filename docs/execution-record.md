# SDD ledger — plan: docs/Schritt-05-Python-Workflow-Umsetzungsplan.md
Ruling: The reviewed directory is a connector snapshot, not a live checkout. Use a separately initialized local implementation branch; do not claim upstream mergeability without rebase. Remote core files checked unchanged via connector. Cost: later integration must compare against upstream.
Ruling: User approved direct execution without additional agents. Perform final self-review, not independent review. Cost: no second independent pair of eyes.
Ruling: Skill helper scripts are not exposed as filesystem executables. Use an equivalent per-task ledger and commits. Cost: manual rather than helper-enforced progress tracking.
Pre-flight: T1 contract feeds T2 import and T3 snapshots; preserve documented signatures.
Pre-flight: T3 snapshot binding feeds T4 review; validate hash before derivation.
Pre-flight: T4 final state feeds T5 delta and T6 export; use IDs, not legacy status text.
Pre-flight: T2 import must not call old importer defaults or invent historic date.
Baseline: 4 tests passing; upstream core file contents checked; root AGENTS.md not found.

Task 1: complete — RED missing contract; GREEN 10 contract tests; full suite 14 passing.
Task 2: complete — RED missing importer; GREEN 6 import tests and full suite 20. Real baseline 192 rows retained; 288 open coverage keys.
Ruling: unknown retrieval date remains null for not_retrieved legacy sources; costs: explicit contract exception prevents fabricated dates.
Task 3: complete — RED missing snapshots; GREEN 7 snapshot tests; suite 27 passing.
Task 4: complete — RED review absent; GREEN 16 review tests, suite 43.
Ruling: Added coverage-target no_info reviews for completed searches without product candidates; avoids invented products. Cost: additive target type in contract, documented in implementation notes.
Task 5: complete — RED missing structured comparison; GREEN 12 comparison tests, suite 55. Deprecated CSV shim cannot assert market events.
Task 6: complete initial pass — RED Excel builder and CLI; GREEN 69 tests. Six sheet previews inspected; final self-review follows.
Ruling: Excel export manifest retains pending independent and visual acceptance; no automatic final export release. Cost: separate exact-file acceptance required after each build.
Final review: self-review per user-approved no-additional-agents scope.
Final: fixed protocol leakage, criterion field evidence, unresolved contradictions, malformed reference lists, snapshot-init identity, review target handling, reviewed-event scope, mixed null sorting, draft deltas and Excel presentation — each semantic regression RED→GREEN, full suite 81 passing.
Ruling: Preserve local branch and deliver portable package rather than offer push/merge; preparatory scope authorizes no remote write. Cost: integration remains later.
Ruling: Generate patch against exact connector-fetched core file bytes; review snapshot had only trailing whitespace differences. Cost: upstream changes outside observed core files still require integration check.
Final review: no remaining reportable critical/important findings; no deferred minor findings recorded.
