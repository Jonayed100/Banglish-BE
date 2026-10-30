# Aethrix / BE ecosystem roadmap

## Available in this preview
- Existing BE 3.1.0 interpreter and language features.
- `aethrix init` project scaffolding.
- `aethrix run` project entry-point execution.
- `aethrix test` execution of `.be` test scripts.
- `aethrix package add` for local package folders and `package list`.
- Existing VS Code syntax extension and browser playground.

## Next engineering milestones
1. Lockfile, semantic-version constraints, package integrity hashes, and reproducible installs.
2. Official package registry with maintainer controls and malware review.
3. Structured test/assertion library and test discovery conventions.
4. Language Server Protocol, formatter, debugger, and diagnostics.
5. Stable standard library and API compatibility policy.
6. Bytecode VM and profiling before considering native compilation.
7. Database adapters and production web framework with security defaults.
8. AI/data-science integrations through maintained Python bridges.
9. Mobile and cloud deployment only after runtime portability and sandboxing are designed.

## Release principles
- Do not execute untrusted BE source on a public server without isolation.
- Do not claim performance, security, compatibility, or production readiness without benchmarks and audits.
- Keep language specification, tests, and implementation in sync.
