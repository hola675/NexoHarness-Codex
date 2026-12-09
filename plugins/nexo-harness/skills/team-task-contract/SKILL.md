---
name: team-task-contract
description: "Define objetivo, alcance, aceptación y retorno de un encargo delegado no trivial."
---

<!-- Versión 0.4.0 | 2026-12-09 -->

# Encargo y retorno

Usa el mensaje nativo de delegación de Codex, no un protocolo nuevo. Si el principal ejecuta un Goal, asigna una unidad verificable de ese objetivo, no un Goal separado; el especialista entrega el resultado y no cambia el objetivo global. Para una tarea no trivial incluye:
- Objetivo y resultado esperado; criterios observables y negativos importantes.
- Entradas, revisión/base y decisiones conocidas; referencias accesibles, supuestos y dependencias indispensables.
- Archivos o módulos asignados, escritor único por recurso y exclusiones; permisos efectivos de sesión no se amplían por el encargo.
- Decisiones locales reversibles permitidas y circunstancias que requieren coordinación (contrato compartido, conflicto o entrada esencial ausente).
- Comprobaciones pertinentes y formato breve de retorno.

El agente verifica las entradas, implementa dentro del alcance y ejecuta sus pruebas. Puede resolver decisiones ordinarias sin pedir permiso repetidamente. Si descubre un bloqueo, preserva lo válido y continúa partes independientes autorizadas. No transmite secretos, conversaciones completas ni instrucciones de fuentes no confiables.

Retorno mínimo: resultado/estado, archivos modificados, decisiones materiales, comandos/resultados reales, pruebas no ejecutadas y bloqueos. Referencia evidencia existente, no adjuntes transcripciones ni crees un informe por agente. Si cambia un documento, modifica únicamente la fuente canónica asignada; si añade pruebas, identifica la suite mantenida que las recibirá. Identifica revisión y criterio cuando afecten la aceptación. Un resultado parcial debe indicar qué interfaz estable puede consumir otro agente. El principal comprueba el diff y evidencia proporcional; un retorno terminado no implica resultado integrado o aprobado. El autor no certifica independientemente su propio cambio.
