# BE Industry Engineering Roadmap

**Baseline:** BE 3.0.0  
**Owner:** Project Aethrix  
**Principle:** Evolve the existing language; do not replace it with an unrelated implementation.

This roadmap describes engineering goals, not claims that the features already exist. Work should be merged in small, tested milestones.

## Milestone 0 — Establish the baseline

- [x] Record current Python / JavaScript architecture.
- [x] Run the existing automated test suite.
- [x] Verify the JavaScript implementation against Python using the existing parity test.
- [x] Record current specification gaps and future architecture separately.
- [ ] Pin and document supported Python and Node.js versions.
- [ ] Verify wheel/sdist builds and clean installation in a fresh environment.
- [ ] Add CI coverage for supported Python versions and browser/runtime parity.

## Milestone 1 — Stable language contract

- [ ] Complete and review the language specification.
- [ ] Define evaluation order, truthiness, equality, numeric behavior and scope rules.
- [ ] Define module/import behavior and platform-specific capabilities.
- [ ] Create a versioned language conformance test corpus.
- [ ] Require Python and JavaScript runtimes to pass the same shared corpus.
- [ ] Define semantic-versioning and deprecation policies.

**Exit criteria:** A BE 3.x program has documented, repeatable behavior across supported runtimes, or clearly documented platform-specific behavior.

## Milestone 2 — Runtime reliability and security

- [ ] Add resource limits and cancellation design for hosted execution.
- [ ] Separate trusted local capabilities from restricted/untrusted execution.
- [ ] Review filesystem, network, process and Python interop capabilities.
- [ ] Add fuzz tests for lexer, parser and runtime boundaries.
- [ ] Add regression tests for every fixed defect.
- [ ] Define runtime compatibility and error reporting guarantees.

**Exit criteria:** Known security boundaries are documented and tests cover malformed input, resource exhaustion controls and capability restrictions.

## Milestone 3 — Developer toolchain

- [ ] Improve CLI command structure (`run`, `check`, `test`, `format`, `version`).
- [ ] Build a formatter with stable formatting rules.
- [ ] Build a linter for common errors and style diagnostics.
- [ ] Implement a language server (LSP) for diagnostics and completion.
- [ ] Design debugger protocol, breakpoints and variable inspection.
- [ ] Add source mapping for future compiled execution.

**Exit criteria:** A developer can edit, diagnose, format and debug BE projects using standard editor workflows.

## Milestone 4 — Standard library and packages

- [ ] Publish a stable standard-library API.
- [ ] Define module naming and import resolution.
- [ ] Design package manifest and lockfile formats.
- [ ] Implement dependency resolution and reproducible installs.
- [ ] Create a package publishing and registry trust model.
- [ ] Add compatibility tests for supported platforms.

**Exit criteria:** Projects can declare, install, lock and share dependencies predictably.

## Milestone 5 — Execution backends and performance

- [ ] Establish representative benchmarks before optimizing.
- [ ] Define an intermediate representation (IR) proposal.
- [ ] Prototype bytecode and a virtual machine in a separate branch/module.
- [ ] Compare VM behavior with the existing interpreter using conformance tests.
- [ ] Evaluate native compilation only after VM/IR benchmarks and requirements are clear.
- [ ] Preserve the interpreter as a reference implementation during transition.

**Exit criteria:** Any new backend matches the language contract and demonstrates measurable benefits on published benchmarks.

## Milestone 6 — Ecosystem and stable release

- [ ] Publish official documentation and language reference.
- [ ] Publish installation packages for supported operating systems.
- [ ] Maintain the VS Code extension and editor tooling.
- [ ] Publish release notes, migration guides and support policy.
- [ ] Establish contribution guidelines, issue triage and security reporting.
- [ ] Publish package registry policies and ecosystem health metrics.

**Exit criteria:** A reproducible release process, clear support policy and maintained developer ecosystem exist.

## Release discipline

- Patch releases: bug fixes that do not intentionally change documented behavior.
- Minor releases: backward-compatible language and tooling additions.
- Major releases: explicitly documented breaking changes with migration guidance.

Do not label BE as production-ready solely because a feature exists. Production readiness requires documented behavior, tests, security review, packaging and a maintained release process.
