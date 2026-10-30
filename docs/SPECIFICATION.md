# BE Language Specification (Draft)

**Language:** BE (Banglish)  
**Implementation baseline:** 3.0.0  
**Status:** Draft / implementation-oriented; not yet a normative 1.0 language standard.

This document records the currently visible language contract. Where behavior is not fully specified, it is marked as an open design question rather than guessed. The implementation and conformance tests remain the source of truth until a reviewed stable specification is published.

## 1. Source files and identifiers

- BE source files use the `.be` extension.
- Language keywords are written using ASCII English letters in Banglish spellings.
- Identifiers use English/ASCII identifier characters; Bengali-script identifiers are currently rejected.
- Keywords are case-sensitive and have one canonical spelling each.
- `#` begins a line comment.
- Statements can be separated by newlines or semicolons where accepted by the parser.

## 2. Canonical keywords in BE 3.0.0

| Purpose | BE spelling |
|---|---|
| Variable declaration | `dhoro` |
| Output | `dekhao` |
| Conditional | `jodi`, `tahole`, `nahole` |
| Loops | `jotokkhon`, `ghuro`, `bar`, `protiti`, `theke`, `porjonto`, `dhap` |
| Loop control | `thamo`, `agao` |
| Functions | `kaj`, `ferot` |
| Classes / instances | `shreni`, `ei`, `upor` |
| Imports | `anao` |
| Error handling | `chesta`, `chhuro` |
| Boolean / null values | `sotti`, `mittha`, `kichuna` |
| Logical / membership | `ebong`, `othoba`, `na`, `moddhe` |

The canonical keyword mapping is maintained in `be/keywords.py`.

## 3. Values and data structures

The current implementation supports:

- numbers;
- text (strings);
- booleans (`sotti`, `mittha`);
- null (`kichuna`);
- lists;
- dictionaries;
- functions and function values;
- classes and instances.

The exact numeric model, overflow behavior, object identity rules and complete conversion rules need a dedicated normative section before a stable specification is declared.

## 4. Statements and expressions

The current grammar includes:

- variable declarations and assignment;
- output statements;
- expression statements;
- `jodi` / `nahole` conditional blocks;
- `jotokkhon`, range-style `ghuro`, repeat-style `ghuro ... bar`, and `protiti` loops;
- `thamo` and `agao` loop control;
- named and anonymous functions, default parameters and named arguments;
- `ferot` return statements;
- class declarations, methods, `ei` and `upor` access;
- `chesta` / `nahole` error handling and `chhuro`;
- `anao` file/module imports;
- list and dictionary literals, calls, indexing and attribute access;
- string templates with `{expression}` interpolation.

The parser's current operator precedence, from lower to higher, is:

1. `othoba`;
2. `ebong`;
3. unary `na`;
4. comparisons and membership (`==`, `!=`, `<`, `<=`, `>`, `>=`, `moddhe`);
5. addition and subtraction;
6. multiplication, division and remainder;
7. unary minus;
8. function calls, indexing and attribute access.

Comparison chaining is currently rejected. Write combined comparisons using `ebong` instead.

## 5. Built-in functions

Built-ins are registered in `be/builtin_functions.py` and platform integrations are maintained in `be/computer.py`. The browser implementation must be checked before claiming a built-in works in all environments.

The canonical registry, argument counts and behavior should be documented from the implementation and tests. This draft intentionally does not claim that every host-platform integration is available in a browser.

## 6. Runtime and platform behavior

BE 3.0.0 includes a Python interpreter and a JavaScript browser interpreter. They are intended to agree on shared behavior. Some capabilities depend on the host environment, including filesystem access, Python-library integration, desktop functionality and web/server integrations.

A program that uses a platform-specific capability must document its runtime requirements.

## 7. Errors

The implementation defines language error categories including syntax, name, type and runtime errors, and supports source line/column information in relevant paths. A stable public specification still needs to define exact error formatting guarantees and which details are portable between runtimes.

## 8. Open specification decisions

These decisions must be resolved through design proposals and tests before declaring a stable language standard:

- exact number model and numeric edge cases;
- truthiness rules for every value type;
- equality versus identity semantics;
- evaluation order and side-effect guarantees;
- scoping, closures and assignment rules;
- class inheritance and method resolution rules;
- import search paths, module caching and circular imports;
- exception matching and propagation rules;
- standard library stability and platform capability boundaries;
- whether optional static types are introduced, and their precise semantics;
- concurrency and asynchronous execution model;
- bytecode and native compilation compatibility requirements.

## 9. Change process

A proposed language change should include:

1. a written design proposal and motivation;
2. syntax and semantic examples;
3. compatibility and migration impact;
4. tests for valid and invalid programs;
5. matching Python and JavaScript behavior where the feature is shared;
6. documentation updates;
7. release-note entry.
