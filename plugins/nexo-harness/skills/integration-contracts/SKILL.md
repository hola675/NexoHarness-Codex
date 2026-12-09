---
name: integration-contracts
description: "Define fronteras de API, IPC, mensajería, archivos o sistemas con autoridades distintas."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Identifica productores, consumidores, dueño de cada dato y efecto, garantías del canal y versión.
- Define esquema, unidades, identidad, autenticación/autorización, errores y compatibilidad, mapeos y orden.
- Distingue entrega, aceptación y efecto confirmado; maneja duplicados, pérdida de respuesta, fallos parciales, reconciliación y deduplicación.
- Evalúa canal según restricciones reales; no asumir exactly-once.
- Planifica coexistencia y retiro de consumidores viejos.
- Verifica contrato en ambos lados, incluidos negativos, caídas y versiones mixtas; entrega límites y ejemplos.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Fronteras entre autoridades, contratos API/IPC/BD, entrega repetida, conciliación y compatibilidad entre versiones. Consulta [referencia especializada](references/architecture-integration-intelligence.md) únicamente cuando corresponda; usa las secciones necesarias. No cargar todas las referencias ni exigirla para ajustes rutinarios. Si falta evidencia, marca el criterio no verificado.
