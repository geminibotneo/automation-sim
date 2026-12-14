# Testing philosophy

This is a **simulation**, not a scripted game. Tests verify that the simulation obeys its rules — never that it reaches a particular emergent outcome.

## Principles
- **Test rules, not outcomes:** Verify mechanics and invariants, never multi-year narratives or calibrated end-state ranges. Changing parameters should freely produce new outcomes without breaking tests.
- **Test in isolation:** Exercise one component or rule at a time with small, explicit inputs. Avoid full-simulation runs or catch-all global checks.
- **Enforce invariants structurally:** Guarantee conservation and bounds inside the operations that mutate state (e.g., transfer and transition methods), rather than repeating end-of-tick checks everywhere. Each domain owns its own limits.
- **Test only agreed rules:** Every test must reflect an explicitly agreed rule. Skip unagreed assumptions, speculative edge cases, and incidental conveniences (like strict determinism or UI-only snapshots).

## Workflow
- New tests are written as plain-English Gherkin features in `tests/features/`.
- Legacy tests live in `tests_old/` and are migrated domain by domain: agree on the rules, write isolated Gherkin tests in `tests/`, and delete transferred or unnecessary tests from `tests_old/` until it is empty.
