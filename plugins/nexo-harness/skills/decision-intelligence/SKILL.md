---
name: decision-intelligence
description: "Resuelve elecciones materiales entre alternativas viables con incertidumbre y reversibilidad."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Define decisión, autoridad, restricciones excluyentes y criterios relevantes.
- Compara beneficios, costes y riesgos con rangos o cualitativos si no hay datos; evita puntuaciones arbitrarias.
- Identifica qué supuesto cambia elección y valor de verificarlo frente a coste de espera.
- Prefiere decisión reversible cuando evidencia insuficiente, con condición de revisión.
- Entrega opción, razones, alternativa y riesgo, sin sustituir decisión reservada al usuario. Si se acepta, actualiza la decisión vigente y su condición de revisión; no generar ADR por cada elección rutinaria.

Respeta AGENTS.md y permisos efectivos. Entrega evidencia y límites; no cargues otras skills por rutina.
