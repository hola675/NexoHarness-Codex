# Especificación vigente — NexoHarness Codex
Revisión 0.3.0 | 2026-12-09

## Producto y alcance
Equipo nativo de ingeniería coordinada en Codex IDE para VS Code Stable y Codex CLI en Windows. Desktop queda fuera del alcance de soporte. Preferencia GPT-6 Luna si está disponible; no fijar modelos ni atribuir ejecución a uno no observado. Mantener paquete local portable, agentes de proyecto, skills con referencias bajo demanda, catálogo con procedencia, herramientas de diagnóstico y evaluación. El checkout anterior y la especificación Desktop de 2026-10-26 son antecedentes, no dependencias. La experiencia base no requiere comprar API, SaaS, MCP comercial ni copiar credenciales.

## Requisitos
| ID | Garantía |
|---|---|
| R01 | Fuente editable única, marketplace/paquete local y perfiles nativos separados; sin rutas personales, enlaces externos ni dependencia de cache global o checkout anterior. |
| R02 | Cada componente aceptado registra procedencia, versión/commit, licencia, modificaciones, dependencias, destino, permisos y evidencia. Importación individual, no catálogos masivos. |
| R03 | Codex dirige, implementa y acepta; especialistas escriben dentro de asignación y permisos reales. Un escritor por recurso; delegación proporcional, independencia verificable cuando obligatoria. |
| R04 | Capacidades externas opcionales, solo ante brecha; verificar disponibilidad, coste, licencia, permisos, datos y autenticación. No duplicar conectores existentes. |
| R05 | Contexto bajo demanda, salidas acotadas y detalle recuperable. Medir calidad/fidelidad y coste observado sobre tareas comparables; no sacrificar garantías. |
| R06 | Instalación, actualización y retirada acotadas, verificables y recuperables, preservando configuración y trabajo ajeno. |
| R07 | Hasta diez documentos canónicos activos; estado actual, historial mínimo, pruebas focalizadas e integración/consolidación en suites existentes. Registro de calidad vigente. |
| R08 | Mejora por observaciones y candidatos verificables; no auto-promoción de reglas, permisos o componentes. No servicio de observación adicional sin brecha y aprobación. |
| R09 | Datos mínimos y privados: sin secretos, prompts completos, registros de clientes ni traslado entre proyectos. |

## Criterios de aceptación
- Validación de catálogo, rutas, referencias, licencias y paquete en CI; instalación aislada y retiro sin dependencia global.
- VS Code y CLI Windows reales: descubrir skills/perfiles, ejecutar encargo de referencia con delegación y escritura independiente, integrar, probar y recuperar continuidad. Confirmar modelo y runtime efectivos; no sustituir evidencia de una superficie por la otra.
- Comparar baseline/candidato en tareas iguales antes de afirmar ahorro o calidad; conservar evidencia y garantías. Probar no-promoción si se añade observación automatizada.
- Ningún componente externo es requisito de funcionamiento base; las integraciones aprobadas requieren pruebas propias y degradación explícita.

## Exclusiones y decisiones pendientes
Otros clientes IA, marketplace público, instalación global por defecto, permisos autoampliados, código propietario no autorizado, nuevos servidores sin necesidad. Licencia raíz pendiente. MultiAgent Workforce/TAC Ops Server: fuentes pendientes, no dependencias; reconsiderar solo si aportan brecha no cubierta. Observación persistente: definir privacidad/retención/exportación y borrado antes de activarla. Umbrales de fidelidad/consumo aún requieren evaluación; no inventarlos. Context-compress, Playwright CLI, A Team, Aegis y otros candidatos no se importan en bloque.

## Fuentes
[Arquitectura](docs/architecture.md), [equipo](docs/workforce.md), [calidad](docs/context-evaluations.md), [estado](docs/vscode-migration.md). Las aprobaciones anteriores y detalles sustituidos quedan en Git; no reactivar propuestas históricas por su presencia en el historial.
