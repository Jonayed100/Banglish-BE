# Security policy

BE is an experimental programming language and interpreter. It is intended for
learning, experimentation, and trusted local development.

## Important execution warning

A BE program may be able to read or write files, download content, start a web
server, open an application window, or call supported Python/JavaScript
libraries. These capabilities mean that running an unknown `.be` file is
similar to running an unknown program.

- Run only BE code you trust.
- Do not run untrusted programs with access to personal files or credentials.
- Do not expose an interpreter process or BE web server directly to the public
  internet as a code-execution service.
- Do not treat the browser Playground as a security sandbox.
- Do not put passwords, API keys, or other secrets in example programs.

## Reporting a vulnerability

Please do not publish exploit details in a public issue. Contact the repository
maintainer privately through the security contact configured on the repository.
If no private contact is configured yet, ask the maintainer to enable GitHub
private vulnerability reporting before sharing sensitive details.

This project does not currently promise a security response SLA.
