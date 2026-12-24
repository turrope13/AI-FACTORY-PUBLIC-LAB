# Synthetic proposal gate — experiment 001

Goal: move beyond trivia and verify whether two independent local Pi sessions can propose a correct repair to small invented functions. Qwen 1.5B and llama.cpp are the same pinned runtime and model already verified in the laboratory. The two proposals are untrusted data: a bounded AST interpreter admits only integer expressions, specified parameter names, basic arithmetic and min/max. No eval, exec, generated shell, file access or model tool calls. The validator rejects unsafe syntax and incorrect results. The fixed oracle checks all 675 clamp and 369 ceiling-division cases, including negative values. A failure is an actual experiment result, not a reason to weaken the validator.

Execution: one operator-created experiment branch triggers one standard public runner, no schedule or recurring task, no paid runner, artifact, cache or external inference API. This branch is a one-off experiment; it does not change the default branch and must not be used as a permanent compute service. No application source or credentials. Public logs contain only validation status and counts, not arbitrary model replies. Main remains unchanged.

## Experiment 002
The first run produced two successful Pi process exits but both proposals were rejected. This separate bounded comparison keeps the semantic oracle unchanged, emits only a fixed rejection category for Pi, and tries two direct localhost requests with JSON schema constrained output. No automatic retry or fallback model. The Pi results remain visible even if the direct structured method passes.
