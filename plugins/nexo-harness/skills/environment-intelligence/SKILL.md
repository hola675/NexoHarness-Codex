---
name: environment-intelligence
description: "Determina condiciones efectivas de host, permisos, recursos y conectividad cuando son inciertas."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Identifica host/target, shell, workspace, usuario, herramientas, recursos y restricciones que afectan la tarea.
- Consulta capacidades expuestas y diagnóstico mínimo; no leer secretos ni configuración ajena.
- Distingue DNS, proxy, red, TLS, permisos y límites de sandbox sin alterar controles.
- Ajusta ruta, comandos y estrategia a evidencia; si no hay acceso real, declara lo no observable.
- Entrega hechos con alcance y vigencia; no asumir que entorno de CI equivale al usuario. Reutiliza diagnóstico vigente salvo cambio material; conserva datos operativos privados fuera del repo. No crear un inventario de host por turno.

Respeta AGENTS.md y permisos efectivos. Entrega evidencia y límites; no cargues otras skills por rutina.
