# Security and privacy

This is an experimental local prototype, not a security-reviewed product.
Do not use it for sensitive or high-stakes information. Report suspected
vulnerabilities privately to the repository maintainers; do not include
secrets or personal information in public issues.

The chat server binds to IPv4 loopback, checks the exact Host and Origin and
requires a fresh per-process token. It sends prompts to the Ollama HTTP API on
the same machine, without using HTTP proxy settings. These controls reduce
browser-origin attacks; they do not protect against a malicious local user or
process, a compromised browser or Ollama, or a separately exposed Ollama API.
Ollama and its models have their own security, privacy and licensing properties.
Review them before use. Chat has no authentication suitable for a public or
shared server; never expose or proxy it to a network.

The static democracy demo keeps proposals and votes in browser localStorage
when available. Anyone with access to that browser profile may see them.
They are not shared votes and do not provide democratic election guarantees.
The scheduler has no remote worker or automatic updates; its local report may
reveal system status. Only run one scheduler instance at a time.

No untrusted remote computation is implemented. An independently reviewed
threat model, explicit consent and revocation, strong isolation, resource limits,
provenance and privacy protections are prerequisites, not existing guarantees.
