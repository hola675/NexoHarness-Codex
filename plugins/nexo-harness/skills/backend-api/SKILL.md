---
name: backend-api
description: "Construye lógica de negocio, servicios y APIs con efectos; no para esquema aislado."
---

<!-- Versión 0.1.0 | 2026-12-09 -->

# Procedimiento

- Define operación, autoridad, actor, regla e invariantes; contrato de entrada/salida/error, autorización por objeto y ámbito, validación y límites.
- Modela transacción, concurrencia, idempotencia e identidad durable; una respuesta perdida no prueba que no hubo efecto.
- Diferencia confirmación, rechazo e incierto, con conciliación y recuperación; no repetir mutación sin garantía.
- Para procesamiento asíncrono define cola, reintentos, cancelación, observabilidad y fallos parciales.
- Conserva compatibilidad de consumidores; prueba positivos, negativos, concurrencia y fallos de frontera con datos ficticios.
- Mide rendimiento solo con referencia.

Aplica AGENTS.md, alcance y permisos efectivos. Usa solo las herramientas necesarias. No cargues otras skills por rutina; si existe una brecha distinta, selecciona el procedimiento pertinente. Entrega evidencia y límites sin inventar ejecución.
