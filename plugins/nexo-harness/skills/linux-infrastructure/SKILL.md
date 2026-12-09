---
name: linux-infrastructure
description: "Diseña y diagnostica servicios, red, permisos y almacenamiento Linux en hosts autorizados."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Procedimiento

- Confirma distribución, versión, init, contenedor/host, usuario y rutas.
- Inspecciona estado y logs focalizados, CPU/memoria/disco, permisos, DNS, rutas, sockets y TLS según síntoma.
- No aplicar sudo, firewall, paquetes o reinicios indiscriminados.
- Prepara cambio mínimo, valida configuración antes de recargar, conserva respaldo y reversión.
- Considera unidad de servicio, reinicio, señales, salud, límites y consistencia de datos.
- Comprueba proceso, puerto y operación de extremo a extremo desde cliente correcto; registra alcance y recuperación.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.

## Conocimiento bajo demanda

Servicios, red, almacenamiento, aislamiento Linux, incidentes y recuperación operativa. Consulta [referencia especializada](references/linux-operations.md) únicamente cuando corresponda; usa las secciones necesarias. No cargar todas las referencias ni exigirla para ajustes rutinarios. Si falta evidencia, marca el criterio no verificado.
