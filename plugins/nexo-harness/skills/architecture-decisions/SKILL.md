---
name: architecture-decisions
description: "Selecciona o evoluciona arquitectura ante decisiones estructurales, contratos o despliegue; no para ajustes locales."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Identifica fuerzas, dominio, autoridad, límites de confianza, calidad y restricciones reales.
- Compara alternativas viables con costes de operación, evolución, compatibilidad y reversibilidad; descarta las que incumplan invariantes.
- Define módulos, dependencias, contratos y propietarios de datos; evita capas y servicios sin necesidad.
- Evalúa resiliencia, degradación y recuperación; prueba incertidumbres con un incremento o PoC acotada.
- Registra decisión, alternativas rechazadas, consecuencias y condición de revisión.
- Para evolución, establece coexistencia, migración, consumidores y retiro verificable.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Decisiones de estructura, dominio, tecnología, evolución, resiliencia o gobierno con incertidumbre material. Consulta [referencia especializada](references/architecture-intelligence.md) únicamente cuando corresponda; usa las secciones necesarias. No cargar todas las referencias ni exigirla para ajustes rutinarios. Si falta evidencia, marca el criterio no verificado.
