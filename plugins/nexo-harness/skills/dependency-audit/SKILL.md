---
name: dependency-audit
description: "Audita versiones, lockfiles, licencias, procedencia y vulnerabilidades de dependencias."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Inventaría versiones realmente resueltas, directas/transitivas, origen, integridad, plataforma y scripts de instalación.
- Contrasta avisos y licencias en fuentes oficiales vigentes; verifica aplicabilidad al uso real y no confundir ausencia de aviso con seguridad.
- Evalúa permisos, mantenimiento y alternativas.
- Propón actualización mínima compatible, retiro o mitigación con pruebas y rollback; no instalar ni cambiar lockfiles automáticamente como auditor.
- Si autorizado a corregir, verifica resolución, build y regresiones y solicita revisión separada.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Procedencia, vulnerabilidades, licencias, SBOM/VEX, artefactos, CI y dependencias de agentes. Consulta [referencia especializada](references/supply-chain-intelligence.md) únicamente cuando corresponda. Selecciona secciones pertinentes; no cargar todas por rutina. Distingue autoría, revisión y evidencia real.
