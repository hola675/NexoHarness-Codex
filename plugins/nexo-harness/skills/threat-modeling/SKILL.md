---
name: threat-modeling
description: "Modela amenazas defensivamente cuando cambian activos, confianza o exposición."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Dibuja límites, activos, actores, identidades, flujo de datos y capacidades de agentes/MCP.
- Identifica escenarios de suplantación, manipulación, fuga, abuso de privilegios, denegación y supply chain relevantes; incluye multitenancy e instrucciones no confiables.
- Prioriza por impacto y condiciones de explotación sin inventar probabilidades.
- Deriva controles y casos negativos verificables; distingue diseño, implementación y enforcement observado.
- No ejecutar pruebas intrusivas fuera de autorización.
- Registra amenazas, mitigaciones, evidencia, riesgo residual y dueño de aceptación.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Amenazas, arquitectura de seguridad, identidad, privacidad, infraestructura, agentes/MCP, incidentes y gobierno. Consulta [referencia especializada](references/threat-intelligence.md) únicamente cuando corresponda. Selecciona secciones pertinentes; no cargar todas por rutina. Distingue autoría, revisión y evidencia real.
