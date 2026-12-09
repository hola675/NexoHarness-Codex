---
name: context-budget
description: Reduce el volumen de contexto y salidas de herramientas en tareas largas, logs extensos o investigación amplia sin perder evidencia decisiva; no mide rendimiento del producto.
---

<!-- Versión 0.3.0 | 2026-12-09 -->

# Presupuesto de contexto y fidelidad

- Empieza por solicitud, instrucciones aplicables, mapa canónico y estado vigente si necesarios. No cargar redirecciones históricas, certificados anteriores o historial Git salvo evidencia decisiva. Busca símbolos antes de leer grandes árboles; amplía solo por dependencia, contradicción o garantía material.
- Acota logs, filas, diffs y resultados de herramientas. Mantén acceso al detalle original; nunca elimines errores, aserciones fallidas, hallazgos de seguridad ni evidencia contradictoria.
- Preserva identificadores, versiones, valores, rutas y decisiones necesarias. Cuando filtres, indica qué se omitió y cómo recuperar evidencia. No guardar datos privados ni transcripciones completas.
- Usa skills y referencias bajo demanda. No repitas lecturas realizadas por un especialista si su evidencia basta; referencia resultados vigentes de CI/pruebas en lugar de copiar logs completos; contrasta resultados críticos de forma focalizada.
- Delega solo si el contexto separado aporta valor frente al coste de coordinación. Usa resource-optimization únicamente si el desperdicio excede el problema de volumen de contexto.
- Compara fidelidad y resultado sobre la misma tarea; bytes y estimaciones son indicadores, no tokens facturados. No recortes garantías ni declares ahorro sin medición. Si la síntesis pierde una condición material, recupera el detalle.

Entrega hechos con rutas, dudas y resultados necesarios para actuar, no una copia del historial.
