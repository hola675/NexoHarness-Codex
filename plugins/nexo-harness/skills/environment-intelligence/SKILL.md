---
name: environment-intelligence
description: "Determina condiciones efectivas de host, permisos, recursos y conectividad cuando son inciertas."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Identifica host/target, shell, workspace, usuario, herramientas, recursos y restricciones que afectan la tarea.
- Consulta capacidades expuestas y diagnóstico mínimo; no leer secretos ni configuración ajena.
- Distingue DNS, proxy, red, TLS, permisos y límites de sandbox sin alterar controles.
- Ajusta ruta, comandos y estrategia a evidencia; si no hay acceso real, declara lo no observable.
- Entrega hechos con alcance y vigencia, no asumir que entorno de CI equivale al usuario.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
