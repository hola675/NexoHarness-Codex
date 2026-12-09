---
name: codebase-navigation
description: "Localiza símbolos, consumidores y puntos de intervención desconocidos; no para búsqueda conocida."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Ancla búsqueda en comportamiento, ruta, error o contrato; usa glob/grep o búsqueda semántica disponible de forma acotada.
- Sigue definiciones, llamadas, rutas, configuración, generación e imports dinámicos; no confundir coincidencia textual con flujo ejecutado.
- Comprueba consumidores y pruebas pertinentes, excluye dependencias/builds salvo necesidad.
- Entrega rutas/símbolos y relación confirmada, no volcado del repositorio.
- Si la relación sigue incierta, indica prueba que la confirma.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
