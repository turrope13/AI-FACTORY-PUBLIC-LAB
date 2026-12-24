# Operating policy — Android only
Public synthetic engineering lab. Do not copy real application sources, user data, private repositories, signing materials, model credentials or proprietary artifacts into this repository.
- Standard Ubuntu runners only, operator-initiated finite engineering jobs; no schedules, paid runners, persistent daemons or unrelated workloads.
- No local neural networks, model weights, external inference APIs, Pi agents or AI model downloads. Retired experiments are not part of the current toolchain.
- No repository write permission in workflows, secrets, or production signing keys.
- Use pinned official Android tooling, Gradle and dependency provenance. Inspect third-party tools before installation; no curl-to-shell installers. Context Mode and other deterministic indexing/filtering tools only, no inference.
- GitHub Actions machines are ephemeral. Reproduce the environment via checked-in setup and tests; no claim that installed software survives jobs.
- Main application repositories remain untouched.
