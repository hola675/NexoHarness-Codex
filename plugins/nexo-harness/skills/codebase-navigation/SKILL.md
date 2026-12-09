---
name: codebase-navigation
description: "Localiza símbolos, consumidores y puntos de intervención desconocidos; no para búsqueda conocida."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Ancla búsqueda en comportamiento, ruta, error o contrato; usa glob/grep o búsqueda semántica disponible de forma acotada.
- Sigue definiciones, llamadas, rutas, configuración, generación e imports dinámicos; no confundir coincidencia textual con flujo ejecutado.
- Comprueba consumidores y pruebas pertinentes, excluye dependencias/builds salvo necesidad.
- Entrega rutas/símbolos, relación confirmada y consumidores afectados; usa el resultado para seleccionar pruebas focalizadas. No generar un índice o mapa persistente por búsqueda.
- Si la relación sigue incierta, indica prueba que la confirma.

Respeta AGENTS.md y permisos efectivos. Entrega evidencia y límites; no cargues otras skills por rutina.
