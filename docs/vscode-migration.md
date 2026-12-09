# Migración NexoHarness Codex — VS Code
Versión 0.1.0 | 2026-12-09

## Decisión
Superficie principal: extensión oficial Codex en VS Code Stable, Windows. Motor: Codex nativo. Modelo preferido GPT-6 Luna seleccionado por el usuario si está disponible en esa superficie. No requerir API de pago ni motor externo. La autorización del usuario prioriza el equipo coordinado, no permisos granulares por agente. Los cambios normales de implementación, pruebas y documentación dentro del alcance se ejecutan sin confirmación repetida. Las acciones externas o de mayor alcance conservan sus autorizaciones.

Fuente de referencia: https://github.com/hola675/Kilo-Global-Harness/blob/main/team/agents/README.md y su catálogo team/skills/README.md. No se copian perfiles completos ni se altera ese repositorio. La especificación Desktop anterior se conserva como evidencia histórica; esta decisión modifica la prioridad de superficie. No se transfiere evidencia CLI/desktop a IDE.

## Flujo mínimo
1. Codex principal identifica objetivo, estado real, aceptación y dependencias.
2. Si hay trabajo independiente, asigna a especialistas pertinentes tareas con archivo/módulo exclusivo; si no, implementa directamente. Máximo dos subagentes abiertos más el líder; revisar consumo antes de aumentar.
3. Cada agente construye, comprueba y retorna evidencia breve. El coordinador integra, resuelve colisiones y corrige o asigna defectos. Ningún agente debe editar un archivo que otro está editando.
4. Ejecutar validación integrada proporcional al riesgo. Un revisor que corrige no certifica de forma independiente su propio cambio; el líder comprueba el resultado.
5. Actualizar changelog/roadmap y contexto durable existente, siguiente tarea y bloqueos. Continuar con el siguiente incremento autorizado sin detenerse en planes innecesarios.

## Roadmap y estado
| Fase | Entrega | Estado |
|---|---|---|
| C01 | Decisión de superficie, roles y flujo nativo; rama de migración | Preparado; revisión pendiente |
| C02 | Nueve perfiles TOML, registro de catálogo y routing | Preparado; validación estática/CI y runtime pendientes |
| C03 | Auditoría selectiva de skills de Kilo; migrar primero routing, task-contract, coordination, context-recovery, implementation-discipline y focused-testing solo cuando no dupliquen lo nativo | Pendiente |
| C04 | Continuidad mínima y adaptación de observabilidad existente si hay brecha demostrada | Pendiente |
| C05 | Instalación piloto en proyecto desechable y prueba real VS Code Windows: modelo, delegación, ediciones independientes, revisión, recuperación | Pendiente |
| C06 | Integración y distribución reversible; actualizar instalación y evidencias | Pendiente |

## Prueba de aceptación C05
Registrar versión de extensión y modelo seleccionado. Abrir un proyecto de prueba confiable, instalar perfiles mediante el instalador existente (primero -WhatIf), abrir sesión nueva y asignar dos cambios independientes con archivos distintos. Confirmar nombres de los agentes, sus resultados reales, diff final, tests, ausencia de sobrescrituras y continuidad al reabrir. Si la extensión no expone Luna o subagentes, registrar BLOCKED, no afirmar éxito ni sustituir modelo silenciosamente. Usar permisos normales del usuario sin intentar evadir el sandbox.

Documentación nativa: https://learn.chatgpt.com/docs/agent-configuration/subagents (consultada 2026-12-09). Los perfiles requieren name, description y developer_instructions; heredan sesión. No fijar model en perfiles hasta verificar disponibilidad de Luna en IDE. No se ha ejecutado Codex VS Code desde esta sesión.

## Continuidad
Siguiente acción concreta: verificar catálogo e instalador de los perfiles nuevos, revisar el diff y preparar el piloto VS Code; después migrar selectivamente las skills contra evidencia. No instalar globalmente ni fusionar main hasta revisar pruebas. Los cambios quedan en work/vscode-coordinated-team.
