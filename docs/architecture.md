# Arquitectura y fronteras de ejecución

## Componentes
| Componente | Fuente / responsabilidad |
|---|---|
| Núcleo y reglas | AGENTS.md, SPEC.md y workflow nativo |
| Catálogo | catalog/components.json; identidad, procedencia, licencias, referencias |
| Adaptador | .agents/plugins/marketplace.json y plugins/nexo-harness; paquete local |
| Workforce | .codex/agents/*.toml y .codex/config.toml; roles nativos por proyecto |
| Eficiencia de contexto | skills selectivas, tools/evaluate-context.mjs, evals |
| Instalación/diagnóstico | tools/install-codex-agents.ps1, remove-codex-agents.ps1, doctor.mjs, package_plugin.py, preparador de piloto |
| MCP/providers | catalog/providers.json; registro, no configuración de ejecución |
| Mejora | Evaluación local y candidatos; observación persistente no implementada como servicio nuevo |

El plugin contiene skills y soportes; el ZIP no instala perfiles .codex/agents. El piloto copia perfiles y skills seleccionados dentro de un destino nuevo, no modifica proyectos existentes. Ver [instalación](installing.md) y [equipo](workforce.md). La configuración de concurrencia es una restricción local, su efecto en IDE debe comprobarse. Los perfiles heredan permisos efectivos: asignación de archivos no es aislamiento técnico.

## Integraciones y límites
No MCP empaquetado ni API adicional obligatoria. Codebase Memory, Playwright y REA figuran como host-managed observados en la sesión original; no son pruebas de disponibilidad en el IDE actual. OpenAI Developer Docs MCP es candidato, sin verificación de coste/descubrimiento; no conectado. Conservar autoridad en [registro de providers](../catalog/providers.json); requisitos de incorporación en [catálogo](skills-migration.md). Servicios con cuenta requieren autorización y no contienen secretos distribuidos. No duplicar GitHub u otros conectores nativos.

## Evolución
Preferir capacidad nativa o CLI acotada; incorporar dependencias solo por brecha. La mejora puede generar candidatos y evaluaciones, no alterar reglas, permisos o componentes sin aceptación. No establecer un segundo orquestador, servicio de memoria ni almacenamiento de logs por defecto. El registro de estado vive en documentos canónicos, la evidencia en CI/Git/artefactos requeridos. No afirmar aislamiento, compatibilidad o ahorro por configuración sola.

Referencias de formato consultadas durante la migración: [Subagentes](https://learn.chatgpt.com/docs/agent-configuration/subagents) y [Skills](https://learn.chatgpt.com/docs/build-skills). Aplicar a versión efectiva; no son evidencia de ejecución.
