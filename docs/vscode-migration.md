# Migración NexoHarness Codex — VS Code
Versión 0.4.0 | 2026-12-09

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
| C03 | Auditoría selectiva de skills de Kilo; migrar primero routing, task-contract, coordination, context-recovery, implementation-discipline y focused-testing solo cuando no dupliquen lo nativo | Implementado; validación integral y runtime pendientes |
| C04 | Continuidad mínima, plantilla portable y preparador del piloto | Implementado; ejecución pendiente |
| C05 | Instalación piloto en proyecto desechable y prueba real VS Code Windows: modelo, delegación, ediciones independientes, revisión, recuperación | Protocolo preparado; runtime NOT_RUN |
| C06 | Integración y distribución reversible; actualizar instalación y evidencias | Pendiente |
| C07 | Evaluación individual de skills, referencias profundas y optimización por evidencia | Catálogo de 45 adaptaciones preparado; equivalencia pendiente |

## Prueba de aceptación C05
Registrar versión de extensión y modelo seleccionado. Abrir un proyecto de prueba confiable, instalar perfiles mediante el instalador existente (primero -WhatIf), abrir sesión nueva y asignar dos cambios independientes con archivos distintos. Confirmar nombres de los agentes, sus resultados reales, diff final, tests, ausencia de sobrescrituras y continuidad al reabrir. Si la extensión no expone Luna o subagentes, registrar BLOCKED, no afirmar éxito ni sustituir modelo silenciosamente. Usar permisos normales del usuario sin intentar evadir el sandbox.

Documentación nativa: https://learn.chatgpt.com/docs/agent-configuration/subagents (consultada 2026-12-09). Los perfiles requieren name, description y developer_instructions; heredan sesión. No fijar model en perfiles hasta verificar disponibilidad de Luna en IDE. No se ha ejecutado Codex VS Code desde esta sesión.

## Continuidad
Siguiente acción concreta: verificar preparador y catálogo/empaquetado; ejecutar piloto C05 según docs/vscode-pilot.md. No declarar C03 certificada hasta ejecutar las comprobaciones. No instalar globalmente ni fusionar main hasta revisar pruebas. Los cambios quedan en work/vscode-coordinated-team.

## C03 — selección de habilidades

Se añadieron seis procedimientos originales concisos al plugin local (0.2.0). Fuente de responsabilidades: seis SKILL.md de Kilo, identificadas por blob en el catálogo. Se conservan garantías de reparto, handoff, concurrencia, efectos inciertos, continuidad, implementación y pruebas; no se importan Task, Swarm, tablas propietarias, scripts, permisos específicos ni un marcador de calidad obligatorio. La skill harness-workflow sigue siendo la entrada general; las otras se cargan por necesidad. La skill context-budget existente no se duplica.

| Skill | Responsabilidad |
|---|---|
| team-routing | Selecciona cuándo delegar trabajo de ingeniería y a qué especialista de Codex; usar al dividir tareas complejas, no en cambios locales sencillos. |
| team-task-contract | Define un encargo delegado verificable y su retorno; usar antes de asignar trabajo no trivial o cuando el handoff sea incompleto. |
| team-coordination | Coordina subagentes activos y tareas dependientes, evita colisiones y libera trabajo listo; usar en ejecución paralela o por etapas. |
| team-context-recovery | Recupera continuidad del proyecto al reabrir, compactar o interrumpir una sesión; usar si falta contexto material, no en cada turno. |
| implementation-discipline | Construye cambios funcionales completos, incrementales y mantenibles; usar al implementar, corregir o refactorizar comportamiento no trivial. |
| focused-testing | Selecciona y mantiene pruebas proporcionales al impacto, detecta regresiones y valida entregas; usar ante cambios materiales, auditoría de pruebas o release. |

Formato consultado: https://developers.openai.com/plugins/build/skills y https://developers.openai.com/plugins/concepts/skills. La activación real en la IDE permanece NOT_RUN. El paquete contiene skills; los perfiles se instalan por separado. No se transfieren resultados de verificación de versiones anteriores.

## C04 — continuidad y piloto portátil

Plantilla de instrucciones de proyecto independiente de las reglas de desarrollo del harness, registro mínimo opcional de continuidad y preparador reproducible para un destino nuevo. Se usan .codex/agents y .agents/skills locales, según https://learn.chatgpt.com/docs/agent-configuration/subagents y https://learn.chatgpt.com/docs/build-skills (consultadas 2026-12-09). El piloto no requiere instalar el marketplace. Se prueban nueve especialistas y ocho skills propias; los auxiliares y la skill de terceros se conservan en el producto pero no son necesarios para este ejercicio. No se añade Observer ni SQLite: no hay brecha de runtime demostrada. Ver [piloto](vscode-pilot.md). El preparador no certifica VS Code.

Se añade la prueba automatizada tests/test_vscode_pilot.py y el workflow vscode-pilot-checks.yml para catálogo, preparación portable y empaquetado en Linux/Windows. Su publicación no equivale a ejecución exitosa; verificar los resultados del commit en GitHub Actions. El piloto IDE sigue NOT_RUN.

## Catálogo ampliado

Plugin candidato 0.3.0: 48 skills (45 correspondientes al inventario Kilo y tres previas de Codex). Se registran 39 adaptaciones originales adicionales por familia. Ver [matriz de migración](skills-migration.md). C05 mantiene su alcance mínimo de 8 skills y no certifica el resto. La CI del commit 213a31f3efdcc1d486db594858fe24df0d73d7ae concluyó success; la nueva revisión necesita su propia ejecución. Próximos pasos: comprobar CI del catálogo ampliado, preparar instalación completa y evaluar cada skill con casos reales.

## C07.1 — especialización Atlas y Lumen

CI del commit 9762aa53e47ddddc7bb1ce3764d12f5dc05e536e: success. Plugin candidato 0.4.0: seis skills reforzadas y seis referencias internas con seis escenarios especializados. El inventario sigue en 48. Próxima especialización: Nexo y Prisma (servicio, integración, persistencia, migraciones y sincronización). C05/C06 y equivalencia funcional siguen pendientes; la CI anterior no se transfiere.

## C07.2 — especialización Nexo y Prisma

CI del commit 8a9c1faae5c92f616d6b1c67fd0c14cb3ad22ff5: success. Plugin candidato 0.5.0: cinco skills reforzadas, cinco referencias internas y cinco escenarios especializados adicionales. Inventario: 48 skills; 11 reforzadas acumuladas. Próxima especialización: Forja (Tauri, Windows, Linux, CI/CD y rendimiento); después Veritas/Bastión y Faro/Ágora. Validación runtime, instalación completa y equivalencia funcional pendientes. No transferir CI previa.

## C07.3 — especialización Forja

CI del commit 60e6325b2fbc5121c08a425d14a2ee67f9ae7b30: success. Plugin candidato 0.6.0: cinco skills reforzadas, cinco referencias internas y cinco escenarios especializados adicionales. Inventario: 48 skills; 16 reforzadas acumuladas. Próxima especialización: Veritas y Bastión (pruebas, revisión y seguridad); después Faro y Ágora. Validación runtime, instalación completa y equivalencia funcional pendientes. No transferir CI previa.

## C07.4 — especialización Veritas y Bastión

CI del commit 0f445395bd2673196bd496bb843f23e06d17a54d: success. Plugin candidato 0.7.0: seis skills reforzadas, seis referencias internas y seis escenarios especializados adicionales. Inventario: 48 skills; 22 reforzadas acumuladas. Próxima especialización: Faro y Ágora (investigación, documentación y edición); después conciliación transversal de skills comunes/contextuales/complementarias y distribución. Validación runtime, instalación completa y equivalencia funcional pendientes. No transferir CI previa.
