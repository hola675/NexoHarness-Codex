# Arquitectura y fronteras de ejecución

## Componentes
| Componente | Fuente / responsabilidad |
|---|---|
| Núcleo y reglas | AGENTS.md, SPEC.md y workflow nativo |
| Catálogo | catalog/components.json; identidad, procedencia, licencias, referencias |
| Adaptador | .agents/plugins/marketplace.json y plugins/nexo-harness; paquete local |
| Workforce | .codex/agents/*.toml y .codex/config.toml; roles nativos por proyecto |
| Eficiencia de contexto | skills selectivas, tools/evaluate-context.mjs, evals |
| Instalación/diagnóstico | tools/install-codex-global.py, doctor.mjs, package_plugin.py, preparador de piloto |
| MCP/providers | catalog/providers.json; registro, no configuración de ejecución |
| Mejora | Evaluación local y candidatos; observación persistente no implementada como servicio nuevo |

El plugin contiene skills y soportes; el ZIP no instala perfiles .codex/agents. El instalador copia el catálogo global de usuario; el piloto de aceptación global crea solo la fixture del proyecto. Las copias aisladas por proyecto quedan para regresión del preparador. Ver [instalación](installing.md) y [equipo](workforce.md). La configuración de concurrencia es una restricción local, su efecto en IDE debe comprobarse. Los perfiles heredan permisos efectivos: asignación de archivos no es aislamiento técnico.

## Integraciones y límites
No MCP empaquetado ni API adicional obligatoria. Codebase Memory, Playwright y REA figuran como host-managed observados en la sesión original; no son pruebas de disponibilidad en el IDE actual. OpenAI Developer Docs MCP es candidato, sin verificación de coste/descubrimiento; no conectado. Conservar autoridad en [registro de providers](../catalog/providers.json); requisitos de incorporación en [catálogo](skills-migration.md). Servicios con cuenta requieren autorización y no contienen secretos distribuidos. No duplicar GitHub u otros conectores nativos.

## Evolución
Preferir capacidad nativa o CLI acotada; incorporar dependencias solo por brecha. La mejora puede generar candidatos y evaluaciones, no alterar reglas, permisos o componentes sin aceptación. No establecer un segundo orquestador, servicio de memoria ni almacenamiento de logs por defecto. El registro de estado vive en documentos canónicos, la evidencia en CI/Git/artefactos requeridos. No afirmar aislamiento, compatibilidad o ahorro por configuración sola.

Referencias de formato consultadas durante la migración: [Subagentes](https://learn.chatgpt.com/docs/agent-configuration/subagents) y [Skills](https://learn.chatgpt.com/docs/build-skills). Aplicar a versión efectiva; no son evidencia de ejecución.

## Núcleo nativo común — VS Code y CLI (2026-12-09)
| Capacidad | Decisión |
|---|---|
| AGENTS.md y config.toml | Defaults de usuario en CODEX_HOME; proyecto confiable conserva sus reglas y overrides; instrucciones por ruta y precedencia nativas. Límite de instrucciones distinto de diez documentos de gestión. |
| Skills | HOME/.agents/skills como instalación global; plugin/marketplace solo como alternativa no simultánea. Una sola instalación activa por nombre. Los metadatos iniciales consumen contexto. |
| Agentes y permisos | Orquestación nativa; cap 2 excluye principal según documentación actual. Instrucciones de rol no sustituyen sandbox. Modelo y esfuerzo se heredan o asignan al spawn si disponible. |
| Goals, plan, compactación, resume | Mecanismos nativos si expuestos; estado canónico breve como recuperación independiente de la sesión. No implementar loops, scheduler ni compactador propio. |
| Hooks | Candidato opt-in: SessionStart/PreCompact/PostCompact para continuidad, Stop/SubagentStop para comprobaciones acotadas. Exigen confianza de definición y prueba por cliente; nunca ejecutar suite completa por herramienta ni elevar permisos. No habilitados. |
| CLI | exec, salida JSONL/schema, review y diagnóstico. Automatización opcional con autenticación y presupuesto autorizados; CI determinista sin modelo sigue siendo base. |
| Desktop | Fuera del alcance de soporte y del gate de entrega; antecedente histórico. No se requiere para el flujo. |
| Observabilidad | Eventos nativos, diff, resultados y CI primero. OTel y memoria local opcionales; no exportar prompts, leer SQLite privado ni duplicar estado. OTel es configuración de usuario, no proyecto. |
| Windows/WSL | Windows nativo para Tauri/MSVC/PowerShell/periféricos; WSL2 solo para toolchain Linux real. No mezclar rutas/cachés. Proxy/TLS por proceso, sin deshabilitar controles. |

La extensión incluye su propio ejecutable Codex; no forzar chatgpt.cliExecutable para igualar CLI. Una sesión escritora sobre la misma ruta; worktree para trabajo independiente, no para eludir permisos. Confirmar versión, flags y cuenta efectivos en IDE y CLI; cloud y Desktop no acreditan el target Windows local.

Fuentes oficiales: [configuración](https://learn.chatgpt.com/docs/config-file/config-basic), [subagents](https://learn.chatgpt.com/docs/agent-configuration/subagents), [skills](https://learn.chatgpt.com/docs/build-skills), [hooks](https://learn.chatgpt.com/docs/hooks), [entornos](https://learn.chatgpt.com/docs/environments/modes), [browser](https://learn.chatgpt.com/docs/browser), [configuración avanzada](https://learn.chatgpt.com/docs/config-file/config-advanced), [sandbox Windows](https://learn.chatgpt.com/docs/windows/windows-sandbox), [goals](https://learn.chatgpt.com/docs/long-running-work). Disponibilidad documental, no ejecución certificada.
