---
name: technology-adaptation
description: "Verifica versión, API y compatibilidad tecnológica cuando la implementación depende de ellas."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Identifica versión resuelta, plataforma, target y capacidad real desde manifiesto/lockfile y entorno.
- Contrasta documentación primaria de esa versión, firmas y ejemplos vigentes; distingue disponibilidad teórica de exposición efectiva.
- Prueba API mínima o build representativo cuando autorizado, considera fallback y degradación.
- Adapta al stack existente sin migración por defecto; propone actualización solo por brecha.
- Registra versión, evidencia y compatibilidad no probada.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
