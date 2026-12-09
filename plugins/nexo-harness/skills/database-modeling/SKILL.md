---
name: database-modeling
description: "Diseña esquema, restricciones, consultas, índices y transacciones ante cambios de persistencia."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Identifica entidades, significado, cardinalidades, autoridad, reglas, carga y ciclo de vida.
- Elige motor por garantías y entorno confirmado; SQLite local cuando procede, no por defecto universal.
- Define PK/FK, unicidad, CHECK, nulabilidad, tipos, unidades y transacciones; confirma enforcement real (por ejemplo FK por conexión en SQLite cuando aplica).
- Separa ámbito multiempresa, acceso y retención; evita secretos y datos reales en fixtures.
- Evalúa consultas representativas y planes antes de indexar.
- Prueba restricciones, concurrencia, consistencia, rollback y recuperación; documenta esquema, límites y migraciones necesarias.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Selección de motor, modelo relacional, consultas, restricciones, multiempresa, seguridad o gobierno de persistencia. Consulta [referencia especializada](references/modeling-intelligence.md) únicamente cuando corresponda; usa las secciones necesarias. No cargar todas las referencias ni exigirla para ajustes rutinarios. Si falta evidencia, marca el criterio no verificado.
