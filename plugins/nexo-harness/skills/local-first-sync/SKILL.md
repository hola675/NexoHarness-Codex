---
name: local-first-sync
description: "Diseña operación offline y sincronización durable entre réplicas; no para almacenamiento local sin réplica."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Fija qué funciona sin red, autoridad por dato/operación, identidad y reglas de conflicto.
- Persiste cambio local y outbox de forma atómica si el motor lo permite; registra progreso y deduplicación en autoridad correspondiente.
- Distingue guardado local, pendiente, confirmado, rechazado e incierto; no reenvíes identidad nueva para esconder un timeout.
- Define causalidad/versiones, tombstones, resolución determinista o humana, recuperación tras cierre, límites y aislamiento por empresa.
- Prueba desconexión, duplicados, reorder, conflicto, pérdida de ACK y reinicio; conserva evidencia de convergencia y operaciones aún pendientes.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Operación offline, replicación, conflictos, cursor, resync, desconexión prolongada o revocación. Consulta [referencia especializada](references/sync-intelligence.md) únicamente cuando corresponda; usa las secciones necesarias. No cargar todas las referencias ni exigirla para ajustes rutinarios. Si falta evidencia, marca el criterio no verificado.
