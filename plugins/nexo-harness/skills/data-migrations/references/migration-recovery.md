# Prisma Migration & Data Recovery Intelligence
Version 0.2.0 | 2026-12-09

## Identity and preconditions
Fix source/target version, engine, tool/history, drift, schema, consumers, volume/space, locks and authorized recovery objective. Do not edit applied migrations without explicit procedure; prefer versioned evolution. Distinguish compatible, irreversible and destructive transformations. Design, rehearsal, execution and acceptance are separate states. No production operation, deletion, restore or real-data copy without specific authorization.

## Transition selection
Small compatible change: direct evolution if consumers tolerate it. Coexistence: expand, migrate/validate, cut over and contract with gates, only when needed. Large backfill: stable-key batches, transform version, checkpoint tied to commit or safe replay, limit and stop condition. Prevent stale reads overwriting new writes via expected version, capture/cutover or reconciliation. Import: staging, identity, format, unit, precision, mapping, provenance, deduplication and auditable rejects. No silent filling, truncation or discard. Do not assume transactional/online DDL or consistent dual writes.

## Cutover gates
Preflight: verified destination and plan identity, permissions, consistent backup, capacity and compatibility. Exclude concurrent executors via actual mechanism; no relaunch if previous migration may still run. Verify equivalence by key, subsets, relationships, totals, units, nulls, constraints and consumers. Equal counts do not prove equivalence. Test interruption/resume and safe repetition. Before retiring old format, verify completed backfill, consumer adaptation/retirement and destructive-step authorization. Distinguish transaction rollback, version rollback, restore, forward fix and compensation; down script cannot recover deleted data.

## Backup and restore
Use supported consistent mechanism including journal/WAL and required dependencies by engine. Identify recoverable point/chain, integrity, version, information protection, destination and window. Rehearse restore only to isolated destination without activating consumers, deliveries or external tasks. Verify structure, constraints, identity, totals, relationships and functional use. Never overwrite source to test. Correct checksum does not prove meaning.
Before serving again, reconcile later writes, uncertain operations, deduplication, queues, cursors and replicas. Revalidate later permissions/revocations, removals and retention against authorized authority independent of old copy. Keep output/consumers isolated if guarantees missing; never restore revoked access. Define return gate, stop condition and fallback. Measure loss and end-to-end time only in representative test; RPO/RTO are agreed targets, not promises.

## Evidence
Synthetic fixtures: version incompatibility, incomplete copy, failure before/after checkpoint, rerun, rejected data, concurrent backfill, old backup with later revocation, uncertain operation and stale replica. Verify source preservation and effects. Record plan, version, execution, equivalence, rejects, recovery and limits. PROPOSED (PROPUESTO), IMPLEMENTED_NOT_RUN (IMPLEMENTADO_NO_EJECUTADO) and observed outcome are distinct.
