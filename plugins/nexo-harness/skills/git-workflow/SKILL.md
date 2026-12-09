---
name: git-workflow
description: "Gestiona ramas, commits, worktrees, PR e integración cuando la tarea requiere operaciones Git materiales."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Verifica raíz, rama, HEAD, estado, diff y referencias remotas pertinentes; preserva cambios ajenos y archivos no rastreados.
- El coordinador controla índice/refs; especialistas mantienen propiedad de archivos.
- Usa ramas/worktrees solo por aislamiento o integración necesaria, con concurrencia limitada por proyecto.
- Selecciona cambios explícitamente y revisa diff staged; commits coherentes con evidencia. Usa Git como historial detallado: conserva en documentos solo decisiones vigentes y cambios materiales; no dupliques logs ni informes por commit.
- No reset destructivo, force-push, limpieza indiscriminada ni cambios de protección.
- Antes de merge verifica base, conflictos, checks y autorización; elimina ramas únicamente tras comprobar integración y autorización.
- Si una publicación tuvo resultado incierto, consulta ref/PR antes de repetir.

Respeta AGENTS.md y permisos efectivos. Entrega evidencia y límites; no cargues otras skills por rutina.
