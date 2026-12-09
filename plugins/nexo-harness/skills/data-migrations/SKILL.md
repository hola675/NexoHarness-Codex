---
name: data-migrations
description: "Diseña migraciones, importaciones, backfills y recuperación de datos existentes."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Fija versión origen/destino, volumen, invariantes, consumidores y ventana de cambio.
- Obtén respaldo consistente y demuestra restauración en entorno seguro antes de un cambio irreversible.
- Diseña transformaciones deterministas, manejo de filas inválidas, transacción o lotes reiniciables e identidad; no duplicar por retry.
- Ensaya con copia sintética/anonimizada, compara conteos, claves, agregados y casos límite, compatibilidad y rendimiento.
- Define corte, rollback o forward-fix según efecto real; no afirmar rollback si se perdió información.
- No ejecutar en producción sin autorización y verificación previa.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Migraciones, importación, backfill, restauración, coexistencia de versiones o recuperación tras interrupción. Consulta [referencia especializada](references/migration-recovery.md) únicamente cuando corresponda; usa las secciones necesarias. No cargar todas las referencias ni exigirla para ajustes rutinarios. Si falta evidencia, marca el criterio no verificado.
