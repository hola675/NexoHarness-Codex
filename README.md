# NexoHarness Codex

Harness local de ingeniería coordinada para la extensión oficial Codex en VS Code y Codex CLI sobre Windows. Desktop no es requisito. Motor y agentes nativos, sin orquestador externo ni API de pago obligatoria.

## Mapa canónico vigente
<!-- canonical-documents:start -->
- [AGENTS.md](AGENTS.md) — Instrucciones de ingeniería.
- [README.md](README.md) — Entrada y mapa canónico.
- [SPEC.md](SPEC.md) — Alcance y requisitos.
- [docs/architecture.md](docs/architecture.md) — Arquitectura y fronteras.
- [docs/workforce.md](docs/workforce.md) — Equipo y coordinación.
- [docs/skills-migration.md](docs/skills-migration.md) — Catálogo y evaluación de habilidades.
- [docs/installing.md](docs/installing.md) — Instalación, empaquetado y operación.
- [docs/vscode-pilot.md](docs/vscode-pilot.md) — Procedimiento de prueba de IDE.
- [docs/context-evaluations.md](docs/context-evaluations.md) — Calidad, pruebas y evidencia vigente.
- [docs/vscode-migration.md](docs/vscode-migration.md) — Estado, roadmap e historial mínimo.
<!-- canonical-documents:end -->

Estas diez fuentes son el conjunto activo. Los nombres antiguos se conservan temporalmente como redirecciones breves; no contienen una segunda versión del contrato. Los componentes, referencias de skills, manifests, tests, fixtures, plantillas y licencias son artefactos del producto, no documentos de gestión adicionales.

## Instalación y arranque
Distribución global Windows V1: usar exclusivamente el artefacto de CI exitoso de MAIN correspondiente a la RC aprobada de V1, o su checkout canónico limpio y verificado. Seguir [instalación](docs/installing.md), verificar el paquete y abrir NexoHarness.cmd; previsualizar antes de instalar o actualizar. No duplicar capacidades por proyecto. Instalación de código separada de activación MCP/hooks y migraciones reales. Es un candidato, no una versión estable ni certificación de CLI/VS Code.

Desde la raíz: `node tools/validate-catalog.mjs`; `node tools/doctor.mjs`; `python -B tests/test_skill_inventory.py -v`; `python -B tests/test_vscode_pilot.py -v`. Ver instalación y empaquetado en la fuente canónica correspondiente. Para conocer versión, revisión comprobada y próximos pasos, consultar el estado y la evidencia vigentes; no duplicarlos aquí.

## Política
Pruebas focalizadas durante implementación; al integrar, consolidar con la suite existente sin perder garantías. Actualizar fuentes canónicas en sitio, no crear informes por fase. No autoaprobar cambios de reglas/permisos, registrar secretos ni publicar sin autorización aplicable.

## Licencia
Licencia propia pendiente de decisión; no se concede permiso general para reutilizar contenido propio. Componentes de terceros conservan sus licencias y [avisos](THIRD-PARTY-NOTICES.md), incluida la adaptación MIT de Agent Harness Skills.
