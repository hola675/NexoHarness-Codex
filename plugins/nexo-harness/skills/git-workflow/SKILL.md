---
name: git-workflow
description: "Gestiona ramas, commits, worktrees, PR e integración cuando la tarea requiere operaciones Git materiales."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Verifica raíz, rama, HEAD, estado, diff y referencias remotas pertinentes; preserva cambios ajenos y archivos no rastreados.
- El coordinador controla índice/refs; especialistas mantienen propiedad de archivos.
- Usa ramas/worktrees solo por aislamiento o integración necesaria, con concurrencia limitada por proyecto.
- Selecciona cambios explícitamente y revisa diff staged; commits coherentes con evidencia.
- No reset destructivo, force-push, limpieza indiscriminada ni cambios de protección.
- Antes de merge verifica base, conflictos, checks y autorización; elimina ramas únicamente tras comprobar integración y autorización.
- Si una publicación tuvo resultado incierto, consulta ref/PR antes de repetir.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
