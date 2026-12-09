---
name: technology-adaptation
description: "Verifica versión, API y compatibilidad tecnológica cuando la implementación depende de ellas."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Identifica versión resuelta, plataforma, target y capacidad real desde manifiesto/lockfile y entorno.
- Contrasta documentación primaria de esa versión, firmas y ejemplos vigentes; distingue disponibilidad teórica de exposición efectiva.
- Prueba API mínima o build representativo cuando autorizado, considera fallback y degradación.
- Adapta al stack existente sin migración por defecto; propone actualización solo por brecha.
- Registra versión, evidencia y compatibilidad no probada en contrato/estado canónico afectado. Reutiliza PoC o prueba existente; integra en suite solo garantías permanentes. No duplicar informe de compatibilidad.

Respeta AGENTS.md y permisos efectivos. Entrega evidencia y límites; no cargues otras skills por rutina.
