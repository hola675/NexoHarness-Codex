---
name: devops-ci
description: "Diseña o corrige CI/CD, compilación, artefactos y distribución reproducible."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Define matrices host/target, versiones, dependencias resueltas, comandos, outputs y gates reales.
- Instala con lockfile y cache por identidad, no confundir cache con validación.
- Permisos mínimos, secretos fuera de logs, cuidado con PR no confiables y acciones externas.
- Ejecuta build/test y verifica artefactos por contenido, procedencia y hash cuando aplica.
- Planifica entrega gradual, rollback y compatibilidad; despliegue solo autorizado.
- CI verde acredita únicamente checks de esa revisión y entorno, no runtime no ejecutado.
- No falsear status ni saltar protección.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
