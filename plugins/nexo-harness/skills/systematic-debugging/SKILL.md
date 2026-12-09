---
name: systematic-debugging
description: "Diagnostica fallos de causa desconocida, regresiones o recurrencias; no sustituye recuperación de sesión."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Captura resultado esperado/observado, versión, entorno, entrada y primera frontera que falla.
- Reproduce de forma segura o declara la limitación; conserva evidencia previa a cambios.
- Formula hipótesis alternativas y elige una comprobación que las distinga; modifica una variable relevante por vez.
- No reintentes mutaciones inciertas sin conciliación ni suprimas errores.
- Corrige causa mínima, añade o ajusta regresión sin relajar el oráculo, compara antes/después y comprueba efectos colaterales.
- Si una hipótesis se agota, reevalúa evidencia en lugar de repetir intentos.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
