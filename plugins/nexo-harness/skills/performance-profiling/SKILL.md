---
name: performance-profiling
description: "Optimiza rendimiento del producto solo ante síntoma o presupuesto medible."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Fija escenario, dispositivo/target, carga, baseline y métricas (latencia, memoria, CPU, I/O, render o arranque).
- Mide con condiciones comparables y perfiles apropiados; distingue caché fría/caliente, red y datos.
- Identifica cuello dominante, formula hipótesis y aplica cambio mínimo sin degradar garantías.
- Repite medición, compara distribución y efectos laterales; evita conclusiones por una sola muestra.
- No añadir telemetría ni dependencias por defecto; si no hay perfil real, presenta hipótesis y prueba pendiente.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
