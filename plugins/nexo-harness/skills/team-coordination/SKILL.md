---
name: team-coordination
description: "Gestiona subagentes activos, recursos exclusivos, dependencias, integración y efectos inciertos."
---

<!-- Versión 0.4.0 | 2026-12-09 -->

# Coordinación activa

Usa las herramientas de subagentes y plan nativos realmente expuestos por Codex. No introduzcas Task, Swarm, polling, un segundo tablero o un motor externo. El principal controla asignaciones, dependencias, integración y estado. Mantén identificadores nativos solo cuando estén disponibles y sean necesarios.

Para cada unidad conserva objetivo, dueño, entradas pendientes, recurso de escritura y estado en el plan nativo disponible; no crear archivos de seguimiento por agente. Una unidad de prueba puede compartir garantía con otra, pero no duplicar runner, fixture ni evidencia sin necesidad. Considera también puertos, bases, fixtures, lockfiles, migraciones y artefactos generados. Un escritor por recurso; asignación textual no es un lock técnico. Si falta aislamiento, secuencia el conflicto, no toda la misión.

Despacha unidades listas con entradas aceptadas y capacidad efectiva. Aprovecha resultados parciales estables sin esperar una ola completa, solo para dependientes que los necesitan. El principal trabaja en partes no solapadas o espera mediante la capacidad nativa, sin preguntas de progreso ni bucles artificiales. Usa seguimiento, mensajes, espera y cierre de hilos nativos si están expuestos. Reutiliza un hilo únicamente para trabajo relacionado con contexto y autoridad aún vigentes; cierra los terminados que ya no se necesitan tras recibir y verificar el retorno y reconciliar efectos. Comprueba capacidad disponible antes de abrir otro; no deduzcas liberación de un cupo por silencio. Integra cada retorno útil y abre la siguiente unidad habilitada. Si no existen subagentes, ejecuta de forma directa o secuencial y decláralo.

Distingue estado operativo observado, resultado aceptado y propiedad de escritura. Error, silencio o cancelación solicitada no prueban cese ni ausencia de efectos. Ante operación incierta, no reenvíes ni reasignes el recurso hasta comprobar cese/aislamiento y reconciliar efectos; para repetir una mutación, acredita que el efecto anterior no existe y no puede aparecer aún, o deduplicación efectiva de la misma identidad e intención, con autorización vigente. Bloquea solo dependientes afectados.

Si cambia un contrato, comunica el delta al responsable; invalida evidencia afectada y no asumas recepción por mensaje enviado. Integra contra criterios, ejecuta comprobaciones transversales y continúa hasta el objetivo autorizado o un bloqueo real. Cierre solo cuando no queden escritores conflictivos ni garantías obligatorias sin declarar. Con Goal activo, el principal mantiene aceptación y estado del objetivo; un subagente no crea otro Goal. Respeta pausa/cancelación del usuario: no lanzar nuevas unidades; comprobar qué escritores y efectos quedaron activos antes de reanudar. Si el runtime no expone estado suficiente, conservar el recurso afectado bloqueado y no simular certeza.
