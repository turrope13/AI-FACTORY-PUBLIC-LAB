# Operating policy

This is a public synthetic engineering test lab. It must not contain actual application sources, user data, private repositories, signing materials, model credentials, or proprietary artifacts. Public job logs are visible to everyone.

- Manual standard Ubuntu runners only. No schedules, larger paid runners, remote desktop tunnels, mining, persistent daemons, or unrelated workloads.
- No repository write permission in workflows. No PR-triggered secret jobs. No personal access tokens, no access to any private repositories.
- Synthetic inputs only. No model-generated shell code is executed.
- Provider must be free; the authenticated test allows only auto/coding:free at the fixed HTTPS endpoint. On failure it stops, with no paid fallback and no retries.
- If the owner elects to test the free provider, create a dedicated token in the provider's account and store it as a repository Actions secret named FREEAI_API_KEY. Do not paste it in chat, commits, issues, variables or workflow logs. Revoke it if no longer needed.
- Context Mode and Pi are tested with no credentials. Third-party dependencies and extensions need additional review before allowing access to any real project.
- GitHub Actions runners are temporary machines for engineering jobs. State does not persist automatically. Standard public runner compute is free under GitHub terms; private repository compute is subject to account limits. Never transfer private project code into this public lab.

## Test evidence

- Initial hardware and synthetic parallel workers: https://github.com/turrope13/AI-FACTORY-PUBLIC-LAB/actions/runs/51619306724
- Android SDK, Gradle and PostgreSQL: https://github.com/turrope13/AI-FACTORY-PUBLIC-LAB/actions/runs/51619567096 (toolchain passed; anonymous FreeAI HTTP 503).
- Pinned Pi, Context Mode and Godot checks: https://github.com/turrope13/AI-FACTORY-PUBLIC-LAB/actions/runs/51619815883

- CPU-only Qwen model test: https://github.com/turrope13/AI-FACTORY-PUBLIC-LAB/actions/runs/51620253753 (both synthetic requests passed, checksum-verified weights and runtime; no API credential).
- Two Pi sessions using localhost model: https://github.com/turrope13/AI-FACTORY-PUBLIC-LAB/actions/runs/51620518558 (test run dispatched).

## Local model lane
The CPU smoke workflow uses Qwen2.5-Coder-1.5B-Instruct Q4_K_M under Apache 2.0 and llama.cpp, with the model's published SHA-256 verified before use. The inference server listens only on 127.0.0.1 and is stopped at job exit. The local model is a limited fallback, not evidence of production-level coding quality. No external API or credentials are required for inference. No real project is connected.
