# BE Architecture

**Status:** Architecture baseline for BE 3.0.0  
**Purpose:** Record the current implementation and define a compatible path toward a more mature toolchain.

## 1. Current implementation

BE currently has two implementations of the language runtime:

- **Python implementation:** the primary command-line/runtime implementation in `be/`.
- **JavaScript implementation:** a browser-compatible implementation in `playground/be.js`.

The implementations are intended to produce equivalent observable results for the shared language behavior. `tests/test_be.py` includes a Node.js-based parity test when Node.js is installed.

### Python execution path

```text
BE source (.be)
    -> be.lexer.tokenize()
    -> be.parser.parse()
    -> AST nodes (be/ast_nodes.py)
    -> be.interpreter.Interpreter
    -> output / runtime effects
```

Related modules:

| Module | Responsibility |
|---|---|
| `be/keywords.py` | Canonical Banglish keyword spellings |
| `be/lexer.py` | Source tokenization |
| `be/parser.py` | Grammar parsing and AST construction |
| `be/ast_nodes.py` | AST node definitions |
| `be/interpreter.py` | Evaluation and statement execution |
| `be/values.py` | Value behavior, equality and display conversions |
| `be/builtin_functions.py` | Cross-platform built-ins |
| `be/computer.py` | Computer/platform-oriented built-ins and integrations |
| `be/errors.py` | Language error types and formatting |
| `be/cli.py` | Command-line interface and REPL |

### Browser execution path

```text
Browser Playground
    -> playground/index.html
    -> playground/keywords.js
    -> playground/be.js
    -> browser output and preview
```

`playground/be-web.js`, `playground/keywords.js`, `playground/examples.js`, `playground/lessons.js`, and the VS Code grammar/package assets are generated or synchronized by `tools/sync.py` and related tooling. Follow the generator instructions instead of editing generated files manually.

## 2. Compatibility principle

The Python and JavaScript implementations are two runtimes for one language, not two separate dialects. Any language feature that is supported in both environments must have matching:

- syntax and parsing behavior;
- value and operator semantics;
- built-in function behavior;
- error categories and useful source locations;
- output formatting.

A feature must not be described as universally supported if it only works in one runtime. Platform-specific capabilities must be clearly documented.

## 3. Target architecture (evolution, not current functionality)

The following is a long-term target. It is **not** implemented by BE 3.0.0 yet.

```text
Source code
   -> Lexer
   -> Parser
   -> AST
   -> Name / scope / semantic analysis
   -> Typed or validated intermediate representation
   -> Execution backend
        -> Tree-walking interpreter (existing compatibility path)
        -> Bytecode virtual machine (future)
        -> Native compilation backend (future / optional)
```

A future bytecode VM or native backend must be introduced alongside the existing interpreter and validated against the same conformance suite. It must not silently change existing BE program behavior.

## 4. Design constraints

1. Keep Banglish source syntax as the language's identity.
2. Preserve the existing MIT license unless the project owner explicitly changes it.
3. Avoid breaking changes in patch releases.
4. Document intentional breaking changes and provide migration guidance for major releases.
5. Keep generated assets reproducible from their source files.
6. Treat execution of untrusted programs as a security boundary; do not expose unrestricted host Python, filesystem or network access through a public service.

## 5. Current gaps to resolve

- Publish a complete, normative language specification.
- Define compatibility guarantees between Python and JavaScript implementations.
- Define the supported platform matrix and platform-specific built-ins.
- Add a documented security model for imports, filesystem, network and process access.
- Define stable module/package behavior and version resolution.
- Design source maps, debugger protocol and language-server behavior before implementing advanced IDE features.
- Benchmark before choosing a VM, JIT or native compiler strategy.
