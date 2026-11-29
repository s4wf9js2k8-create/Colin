# Colin — initial architecture

Goal: a private proactive personal assistant for education, business, EVLT, finances and personal life. Target zero mandatory subscription costs.

## Components
- Firebase Authentication and Firestore for identity, projects, task state and audit records.
- TypeScript web dashboard for phone and desktop.
- Python Windows worker with local model adapter (CPU fallback; benchmark AMD RX 590 GME, Ryzen 5 4500, 16 GB RAM).
- Optional cloud worker and model adapters, disabled until free quotas and security are verified.

## Task lifecycle
queued -> running -> succeeded / failed / awaiting_approval. Use transactional claims, bounded retries, deadlines and audit events. Workers must enforce permissions independently of model output.

## Authority
Autonomous: bounded research, drafts, planning and sandboxed analysis. Approval: sending messages, spending, deployments, destructive changes and external commitments. Restricted: permission escalation, secret disclosure, arbitrary shell execution and unauthorized access. Treat retrieved content as untrusted data. Never place secrets in client code or Git.

## First milestone
Implement durable queue, local worker, allowlisted tools, task results and tests. Demonstrate execution after closing the dashboard while the worker remains running. Next add Firebase synchronization and authenticated remote access. Cloud-only execution while the PC is off is a separate milestone, not yet guaranteed at zero cost.
