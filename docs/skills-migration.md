# Migración de habilidades a Codex
Versión 0.1.0 | 2026-12-09

Inventario de origen: team/skills/README.md de Kilo-Global-Harness, blob 108aac305cae65604df6f45829eb1f3ec87550e9. 45 habilidades distintas (13 comunes, 21 especializadas, 5 contextuales, 6 complementarias). Seis adaptaciones C03 existentes y 39 nuevas, originales y resumidas a partir de las responsabilidades, descripción y estructura de origen. No se copiaron referencias extensas, runtime Kilo ni dependencias. Esta cobertura de catálogo no demuestra equivalencia funcional ni revisión profunda de cada referencia. La fuente original permanece intacta. Cada nuevo registro identifica versión y blob de origen.

## Inventario
### comun (13)

- [team-routing](../plugins/nexo-harness/skills/team-routing/SKILL.md)
- [team-task-contract](../plugins/nexo-harness/skills/team-task-contract/SKILL.md)
- [team-coordination](../plugins/nexo-harness/skills/team-coordination/SKILL.md)
- [team-context-recovery](../plugins/nexo-harness/skills/team-context-recovery/SKILL.md)
- [implementation-discipline](../plugins/nexo-harness/skills/implementation-discipline/SKILL.md)
- [focused-testing](../plugins/nexo-harness/skills/focused-testing/SKILL.md)
- [requirements-acceptance](../plugins/nexo-harness/skills/requirements-acceptance/SKILL.md)
- [architecture-decisions](../plugins/nexo-harness/skills/architecture-decisions/SKILL.md)
- [systematic-debugging](../plugins/nexo-harness/skills/systematic-debugging/SKILL.md)
- [git-workflow](../plugins/nexo-harness/skills/git-workflow/SKILL.md)
- [tool-mcp-discovery](../plugins/nexo-harness/skills/tool-mcp-discovery/SKILL.md)
- [secure-development](../plugins/nexo-harness/skills/secure-development/SKILL.md)
- [skill-authoring](../plugins/nexo-harness/skills/skill-authoring/SKILL.md)

### especializada (21)

- [ux-product-design](../plugins/nexo-harness/skills/ux-product-design/SKILL.md)
- [design-system](../plugins/nexo-harness/skills/design-system/SKILL.md)
- [frontend-engineering](../plugins/nexo-harness/skills/frontend-engineering/SKILL.md)
- [accessibility](../plugins/nexo-harness/skills/accessibility/SKILL.md)
- [visual-ui-review](../plugins/nexo-harness/skills/visual-ui-review/SKILL.md)
- [backend-api](../plugins/nexo-harness/skills/backend-api/SKILL.md)
- [integration-contracts](../plugins/nexo-harness/skills/integration-contracts/SKILL.md)
- [database-modeling](../plugins/nexo-harness/skills/database-modeling/SKILL.md)
- [data-migrations](../plugins/nexo-harness/skills/data-migrations/SKILL.md)
- [local-first-sync](../plugins/nexo-harness/skills/local-first-sync/SKILL.md)
- [desktop-tauri](../plugins/nexo-harness/skills/desktop-tauri/SKILL.md)
- [windows-powershell](../plugins/nexo-harness/skills/windows-powershell/SKILL.md)
- [linux-infrastructure](../plugins/nexo-harness/skills/linux-infrastructure/SKILL.md)
- [devops-ci](../plugins/nexo-harness/skills/devops-ci/SKILL.md)
- [performance-profiling](../plugins/nexo-harness/skills/performance-profiling/SKILL.md)
- [test-automation](../plugins/nexo-harness/skills/test-automation/SKILL.md)
- [code-review](../plugins/nexo-harness/skills/code-review/SKILL.md)
- [threat-modeling](../plugins/nexo-harness/skills/threat-modeling/SKILL.md)
- [dependency-audit](../plugins/nexo-harness/skills/dependency-audit/SKILL.md)
- [technical-documentation](../plugins/nexo-harness/skills/technical-documentation/SKILL.md)
- [editorial-writing](../plugins/nexo-harness/skills/editorial-writing/SKILL.md)

### contextual (5)

- [project-intelligence](../plugins/nexo-harness/skills/project-intelligence/SKILL.md)
- [codebase-navigation](../plugins/nexo-harness/skills/codebase-navigation/SKILL.md)
- [technology-adaptation](../plugins/nexo-harness/skills/technology-adaptation/SKILL.md)
- [environment-intelligence](../plugins/nexo-harness/skills/environment-intelligence/SKILL.md)
- [business-domain-intelligence](../plugins/nexo-harness/skills/business-domain-intelligence/SKILL.md)

### complementaria (6)

- [critical-reasoning](../plugins/nexo-harness/skills/critical-reasoning/SKILL.md)
- [creative-problem-solving](../plugins/nexo-harness/skills/creative-problem-solving/SKILL.md)
- [systems-thinking](../plugins/nexo-harness/skills/systems-thinking/SKILL.md)
- [decision-intelligence](../plugins/nexo-harness/skills/decision-intelligence/SKILL.md)
- [knowledge-synthesis](../plugins/nexo-harness/skills/knowledge-synthesis/SKILL.md)
- [resource-optimization](../plugins/nexo-harness/skills/resource-optimization/SKILL.md)

Tres skills adicionales propias del entorno Codex: harness-workflow, context-budget, repo-harness-assessment (adaptada de tercero). Total plugin: 48. El piloto C05 conserva 8 skills propias seleccionadas: no es prueba de las 48 ni instalador completo. La distribución completa C06 deberá copiar referencias autorizadas y evitar duplicación con plugins globales.

## Optimización y evaluación

No cargar habilidades por agente ni por familia. Elegir por descripción, resultado y brecha. No duplicar plan nativo, instrucciones globales ni reglas de permisos. Separar requisitos de decisión estructural, implementación de pruebas, descubrimiento de diagnóstico, coste de trabajo de rendimiento del producto. Cada skill necesita al menos un caso de activación positiva, uno negativo y una tarea con verificación real; las que incluyen especializaciones profundas (Crystal World, arquitectura, backend, datos, plataforma, seguridad, investigación y edición) requieren contraste de referencias por subdominio antes de declarar equivalencia. Medir contexto y retrabajo sin perder garantías. C05 valida coordinación básica; C07 validará selección y utilidad del catálogo ampliado. No transferir PASS previo.

## Matriz de evaluación inicial

[Casos](../evals/skills/cases.json): 48 registros con escenario positivo, negativo y criterio observable. El test de inventario comprueba correspondencia exacta con el catálogo, no comportamiento del modelo. Los casos se ejecutarán con el mismo modelo, versión, entradas y permisos; registrar selección real, resultado, evidencia, tiempo y uso disponible. Mantener resultados de ejecución separados de la definición. NOT_RUN no equivale a fallo ni a PASS. Comparar baseline nativa sin skill y candidata cuando sea viable, sin activar todo el catálogo. Se optimizaron también harness-workflow, context-budget y la frontera del evaluador MIT; las seis C03 conservan su implementación inicial y disponen de casos propios.

## C07.1 — Atlas y Lumen

Seis skills v0.2.0 incorporan seis referencias originales de carga selectiva. Architecture Intelligence incluye estructura, dominio, tecnología, evolución, resiliencia y gobierno. Crystal World incluye experiencia, material Premium/Professional/Lite, color/tipo/assets, ingeniería adaptativa, accesibilidad y calidad visual. Se contrastaron secciones y extractos de los siete documentos de referencia Lumen y del SKILL de Atlas; no es una conciliación semántica exhaustiva de todas las líneas. Seis escenarios especializados añadidos a la matriz (NOT_RUN). Fuentes registradas por blob en catálogo. Las referencias quedan dentro del plugin y no son nuevas skills. El piloto reducido C05 no las incluye. Validación de paquete y runtime de la revisión pendientes.

## C07.2 — Nexo y Prisma

Cinco skills v0.2.0 incorporan cinco referencias originales de carga selectiva: garantías de servicio, integración, modelado y gobierno, migraciones y restauración, sincronización local-first. Se contrastaron secciones y extractos de los cinco SKILL y cinco referencias de origen; no es una conciliación semántica exhaustiva de todas las líneas. Se preserva identidad de operación, autorización actual, autoridad por empresa, evidencia real de transacciones y barrera de retorno después de restauración. Cinco escenarios especializados añadidos (NOT_RUN). Fuentes registradas por blob; sin MCP propietario ni motor nuevo. Total acumulado: 11 skills reforzadas y 11 referencias C07. El piloto C05 reducido no certifica el catálogo completo.

## C07.3 — Forja

Cinco skills v0.2.0 incorporan cinco referencias originales de carga selectiva: Tauri y plataformas nativas, automatización y conectividad Windows, Linux y resiliencia, build/CI/CD/distribución, rendimiento y observabilidad. Se contrastaron secciones y extractos de los cinco SKILL y cinco referencias de origen; no es una conciliación semántica exhaustiva de todas las líneas. Se preserva compatibilidad por target, diagnóstico TLS/proxy sin degradar controles, propiedad y retorno de mutaciones, confianza de CI, identidad del artefacto y medición real. Cinco escenarios especializados añadidos (NOT_RUN). Fuentes registradas por blob; sin MCP propietario ni motor nuevo. Total acumulado: 16 skills reforzadas y 16 referencias C07. El piloto C05 reducido no certifica el catálogo completo.

## C07.4 — Veritas y Bastión

Seis skills v0.2.0 incorporan seis referencias originales de carga selectiva: estrategia de pruebas, revisión y gobierno, línea base focalizada, amenazas, cadena de suministro y construcción segura. Se contrastaron secciones y extractos de seis SKILL y cinco referencias de origen; no es una conciliación semántica exhaustiva de todas las líneas. Se preserva independencia por delta, oráculos, sensibilidad, autoridad, procedencia y recuperación. Veritas y Bastión pueden implementar o corregir como escritores asignados; cuando actúan como revisores independientes no modifican el objeto revisado. No se importa marcador obligatorio Kilo ni expediente paralelo. Seis escenarios especializados añadidos (NOT_RUN). Fuentes registradas por blob; sin MCP propietario ni motor nuevo. Total acumulado: 22 skills reforzadas y 22 referencias C07. El piloto C05 reducido no certifica el catálogo completo.
