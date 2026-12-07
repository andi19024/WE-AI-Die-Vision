# WE Compute: Voluntary Distributed Computing Proposal

**Status: proposal only.** This repository currently has no distributed worker
network or remote job execution. The local scheduler does not contact workers.
This document sets review requirements for any future implementation; it is not
a claim that distributed execution is already safe.

## Goals and non-goals

WE Compute should let people knowingly contribute limited computing resources
to transparent, useful projects while retaining control of their devices and
data. Participation must be voluntary, understandable, and reversible.

The design must not install or start workers without an explicit user action,
run arbitrary commands supplied by a coordinator, access private user data by
default, hide participation, or propagate to other devices. It must not change
project code or update itself as a result of a compute job.

## Proposed components

1. **Volunteer-controlled worker.** The worker is an open-source program that
   remains stopped until a person starts it. Before joining a task, it shows
   the task purpose, publisher, software version, data required, resource
   budget, expected duration, and any network access. The person chooses a
   resource limit and can pause, stop, or leave at any time. It does not start
   at boot unless the person separately enables that behavior with clear
   disclosure.
2. **Optional coordinator.** A coordinator may advertise and queue jobs, but
   it is not trusted to grant itself permissions on a worker. Participants
   should be able to choose a coordinator; the protocol should not require one
   organization to control all participation. Coordinators receive only the
   metadata needed to match a worker to a task.
3. **Reviewed task publisher.** Tasks use a versioned, machine-readable
   manifest and a previously reviewed, allow-listed task implementation.
   Production task releases should have a public source revision, reproducible
   build information, and signatures from at least two authorized maintainers.
   The worker verifies signatures against locally configured trust roots and
   checks revocation information. A valid signature establishes provenance; it
   does not establish that a task is harmless.
4. **Isolated execution.** The worker runs a task in a disposable,
   unprivileged environment. The default policy denies network access, host
   filesystem access, device access, and persistent writes. The worker applies
   CPU, memory, storage, output-size, and wall-clock limits. A container alone
   is not considered a sufficient security boundary. If the required
   operating-system isolation is unavailable, the worker must refuse the job
   rather than silently run it with fewer protections.
5. **Result verification.** The worker returns only the declared result and
   minimal task metadata, signed by the worker for integrity in transit.
   Coordinators validate outputs using task-specific checks, deterministic
   recomputation where practical, or independently assigned duplicate work.
   Redundant results can detect some errors but do not prove correctness when
   workers collude or share a compromised implementation.

## Job and data rules

Each immutable job manifest should identify the task type and version, code or
runtime digest, input digest and classification, required permissions, maximum
resource use, expiry, output schema and size limit, and verification method.
Workers reject unknown task types, changed digests, expired jobs, excessive
budgets, and permissions outside the user's policy. Jobs do not contain
arbitrary shell commands or a mechanism to fetch and execute new code.

Public, non-sensitive test data should be the only data used in an initial
pilot. Private prompts, chat history, files, credentials, and device
identifiers are excluded by default. Any later task that needs personal data
must explain exactly what leaves the device, who can receive it, and how long
it is retained; the person must review and approve that specific disclosure.
The worker keeps diagnostic logs locally by default. Participation telemetry
is off unless separately and explicitly enabled.

Use authenticated, encrypted transport for coordinator connections, while
also verifying signed manifests independently of the connection. Do not treat
transport encryption as authorization to run a task. Minimize coordinator
visibility into worker identity, availability, and participation history, and
explain unavoidable network metadata to participants.

## Threats and safeguards

| Threat | Required safeguard | Remaining limitation |
|---|---|---|
| Malicious or compromised coordinator | Coordinator cannot issue commands; worker enforces local policy and verifies signed, allow-listed manifests. | A compromised task publisher or signing key can still authorize a harmful task; revoke keys and stop workers promptly. |
| Malicious task or runtime | Reviewed, pinned task versions; least privilege; disposable OS isolation; resource limits; fail closed if isolation is unavailable. | Isolation reduces risk but cannot guarantee protection from operating-system or hardware vulnerabilities. |
| Private-data exposure | Public test data first; deny local data access by default; per-task disclosure and consent; data minimization. | A person may knowingly approve a disclosure that is later mishandled by a recipient. |
| False or manipulated results | Task-specific validation, reproducible checks, and independent duplicate execution where feasible. | Colluding workers and flawed verification logic can produce plausible false results. |
| Unwanted resource use | Explicit start, visible limits and status, pause/stop controls, job expiry, and no hidden background work. | Actual energy use and performance vary by device and workload; measure and report them. |
| Coordinator metadata collection | Optional coordinators, minimal metadata, short retention, and transparent privacy notices. | Network connections can reveal an IP address and participation timing to the chosen coordinator. |

## Release gates

Do not begin a public worker pilot until all of the following are reviewed and
documented:

- A protocol specification, abuse cases, data-flow diagram, and privacy impact
  assessment.
- Independent security review of the worker, task publisher, signing-key
  process, coordinator protocol, and isolation mechanism.
- Tests proving consent, permission checks, resource limits, cancellation,
  expiry, signature rejection, key revocation, cleanup, and fail-closed
  behavior.
- A reproducible release process, vulnerability reporting process, and
  participant-facing explanation of risks and limits.
- A small, opt-in pilot using non-sensitive tasks, with published measurements
  of reliability, resource consumption, and result quality.

Until these gates are met, keep the current local-only behavior. Do not
advertise a worker network or claim that this proposal has been implemented.
