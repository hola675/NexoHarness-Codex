# NexoHarness Codex

Harness local de ingeniería coordinada para la extensión oficial Codex en VS Code sobre Windows. Usa capacidades nativas, sin motor externo. La CLI y Desktop anteriores se conservan como referencia histórica.

## Estado
Plugin candidato 0.8.0: nueve especialistas, tres agentes auxiliares y 49 skills con carga selectiva, incluidas 24 referencias especializadas. Modelo preferido GPT-6 Luna si está disponible. CI de la corrección del piloto anterior PASS; nueva revisión y runtime IDE pendientes. [Estado y roadmap](docs/vscode-migration.md).

## Arranque y fuentes de verdad
- [Reglas del repositorio](AGENTS.md), [catálogo](catalog/components.json) y [evaluación de skills](docs/skills-migration.md).
- [Piloto local VS Code](docs/vscode-pilot.md), [instalación](docs/installing.md), [empaquetado](docs/packaging.md).
- [Especificación previa](SPEC.md), [arquitectura](docs/architecture.md), [roles](docs/workforce.md), [avisos de terceros](THIRD-PARTY-NOTICES.md). Consolidación de documentación heredada pendiente; no declarar todos estos documentos vigentes sin conciliación.

Validar catálogo: `node tools/validate-catalog.mjs`. Doctor: `node tools/doctor.mjs`. Pruebas focalizadas del piloto: `python -B tests/test_vscode_pilot.py -v`. Inventario: `python -B tests/test_skill_inventory.py -v`. Empaquetar: `python tools/package_plugin.py`. Ejecutar desde raíz con runtimes compatibles.

## Política
Hasta diez documentos canónicos activos por proyecto; estado vigente e historial mínimo. Durante implementación, pruebas focalizadas; al integrar, consolidar con suite existente sin perder regresiones o garantías. Un registro vigente de calidad, no certificados por fase. No autoaprobar cambios de permisos, reglas o componentes canónicos. No registrar secretos.

## Licencia
Licencia propia pendiente de decisión; no se concede permiso general para reutilizar contenido propio. Componentes de terceros conservan licencias y avisos, incluida la adaptación MIT de Agent Harness Skills.
