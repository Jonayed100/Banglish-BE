# BE Dynamic Runtime — 3.1.0

Status: implemented foundation; not a claim of complete production maturity.

## Dynamic typing

BE does not require variable type declarations. A name may be assigned a value of one type and later assigned a value of another type. The runtime determines the value type when an operation executes. For example:

```be
dhoro item = 17
dekhao dhoron(item)       # number
item = "BE"
dekhao dhoron(item)       # text
item = [1, 2, 3]
dekhao dhoron(item)       # list
```

## Runtime inspection

- `dhoron(value)` returns the runtime type name (`number`, `text`, `boolean`, `null`, `list`, `dictionary`, `function`, `class`, or the BE class name for an instance).
- `ache(container, key)` returns a boolean without raising a missing-key/missing-member error. It supports dictionary keys, valid list/text positions (including negative positions), BE object fields and methods, and BE class methods. Unsupported container types raise a BE type error.
- Dynamic assignment remains available for names, list/dictionary entries and object fields, subject to the existing interpreter rules.

## Cross-runtime contract

The Python interpreter and browser JavaScript interpreter both implement `ache`. The shared parity test suite exercises the browser interpreter against Python output. Any future runtime feature must be added to both implementations or explicitly marked platform-specific.

## Example

```be
dhoro account = {"username": "ari", "active": sotti}
account.username = "arif"
account.level = 3

jodi ache(account, "level") tahole {
    dekhao "Level: {account.level}"
}

dhoro value = 5
value = "five"
dekhao dhoron(value)
```

## What this does not mean

BE 3.1.0 is dynamically typed, but that alone does not make it a complete, production-ready dynamic language. Further work remains: formal semantics for all edge cases, broader reflection, module/package lifecycle, garbage-collection strategy for future VM backends, debugger/LSP integration, sandboxing, performance benchmarks, fuzzing and a larger conformance suite. The bytecode VM and native compiler remain future roadmap items.
