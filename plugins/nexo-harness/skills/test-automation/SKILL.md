---
name: test-automation
description: "Diseña pruebas automatizadas sensibles a defectos, no para ejecutar una prueba conocida."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Define garantía, oráculo observable y defecto que debe detectar; selecciona unidad, contrato, integración, E2E o compatibilidad por frontera real.
- Usa fixtures aisladas, determinismo, tiempos controlados, datos sintéticos, casos positivos, negativos, límites y concurrencia.
- Mock solo fuera de frontera que se quiere probar.
- Demuestra sensibilidad con reproducción roja/verde o contraste discriminante cuando viable; no inventar resultado previo.
- Controla flaky por causa, no reintentos hasta verde; comprueba descubrimiento y número de casos.
- Entrega comandos, cobertura semántica y brechas.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Diseño de pruebas con oráculos independientes, integración, E2E, regresión y compatibilidad. Consulta [referencia especializada](references/test-intelligence.md) únicamente cuando corresponda. Selecciona secciones pertinentes; no cargar todas por rutina. Distingue autoría, revisión y evidencia real.
