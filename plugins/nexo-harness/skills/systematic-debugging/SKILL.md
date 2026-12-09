---
name: systematic-debugging
description: "Diagnostica fallos de causa desconocida, regresiones o recurrencias; no sustituye recuperación de sesión."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Captura resultado esperado/observado, versión, entorno, entrada y primera frontera que falla.
- Reproduce de forma segura o declara la limitación; conserva evidencia previa a cambios.
- Formula hipótesis alternativas y elige una comprobación que las distinga; modifica una variable relevante por vez.
- No reintentes mutaciones inciertas sin conciliación ni suprimas errores.
- Corrige causa mínima y reutiliza pruebas/fixtures existentes; integra una regresión única si falta, sin relajar el oráculo. Compara antes/después y comprueba efectos colaterales. Conserva evidencia mínima del diagnóstico, no un informe por intento.
- Si una hipótesis se agota, reevalúa evidencia en lugar de repetir intentos.

Respeta AGENTS.md y permisos efectivos. Entrega evidencia y límites; no cargues otras skills por rutina.
