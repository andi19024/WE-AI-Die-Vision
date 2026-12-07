# Prototype audit

Scope: `app.py`, `automation.py`, `index.html`, and the existing Python tests
on the original default branch. This is a source review, not a penetration test
or independent security certification.

## Findings and disposition

- The local chat server served the democracy demo, which did not send chat
  requests. A separate chat page now uses the existing loopback API.
- Chat request framing and upstream response validation were incomplete.
  Requests now reject duplicate lengths and transfer encoding, limit body
  size and read time, validate input, and reject oversized or malformed
  Ollama responses. Host, Origin and the per-process token remain mandatory.
- The scheduler wrote to a predictable temporary path, which could follow a
  pre-existing symlink. It now writes a private, uniquely created temporary
  file and atomically replaces the report.
- The democracy demo silently falls back when localStorage is unavailable and
  does not validate every stored entry. A separate pending demo pull request
  addresses storage feedback and browser testing; malformed stored entries
  still require review.

## Remaining risks

The local HTTP server is not hardened for hostile local users, shared machines,
network exposure or denial-of-service. Ollama, model behavior and external
model downloads have not been independently reviewed. Browser storage is
readable by other users of the same browser profile. Test coverage does not
establish that the system is secure, and no distributed execution exists.
The workflows pin direct actions to commit IDs; maintainers must still review
updates and transitive action dependencies as part of a supply-chain policy.
See [SECURITY.md](SECURITY.md) for boundaries and responsible reporting.
