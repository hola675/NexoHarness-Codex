# Instalación, distribución y operación

## Piloto VS Code
Usar [protocolo C05](vscode-pilot.md) para destino nuevo descartable. Copia local de nueve perfiles y nueve skills con referencia aprobada. No es instalador general; no toca globales. Confirmar descubrimiento e invocación en IDE y evitar duplicar skills si el plugin ya está instalado.

## Roles en proyecto existente
Previsualizar y luego aplicar solo si el usuario autorizó el proyecto y se revisó el plan:
```powershell
pwsh -NoProfile -File .\tools\install-codex-agents.ps1 -TargetPath D:\Proyectos\MiProyecto -WhatIf
pwsh -NoProfile -File .\tools\install-codex-agents.ps1 -TargetPath D:\Proyectos\MiProyecto
```
Requiere destino existente; rechaza globales, enlaces y perfiles conflictivos; conserva configuración existente. La configuración de concurrencia se crea si falta. Retiro:
```powershell
pwsh -NoProfile -File .\tools\remove-codex-agents.ps1 -TargetPath D:\Proyectos\MiProyecto -WhatIf
pwsh -NoProfile -File .\tools\remove-codex-agents.ps1 -TargetPath D:\Proyectos\MiProyecto
```
Retira perfiles idénticos, conserva editados/config/directorios. No equiparar estas acciones con instalar/remover skills. Distribución completa para proyectos existentes (C06) pendiente.

## Plugin y paquete
Marketplace repo-local .agents/plugins/marketplace.json apunta a plugins/nexo-harness. En CLI/Desktop compatible, agregar la fuente local, seleccionar e instalar nexo-harness y abrir sesión nueva según superficie; verificar visibilidad, origen y carga real. La copia de caché no es fuente editable. CLI histórica verificada con CODEX_HOME aislado; Desktop UI no verificada. No afirmar compatibilidad IDE por esa prueba.
```powershell
python .\tools\package_plugin.py
python .\tools\package_plugin.py --output D:\ruta\nexo-harness.zip
```
Python 3.9+ para empaquetar; 3.11+ para preparador. ZIP contiene plugin.json, skills, soportes y avisos/licencias, no perfiles ni marketplace ni credenciales. Rechaza destino existente salvo --force explícito; valida listado, bytes, CRC, rutas, enlaces y catálogo. Orden y metadatos normalizados; el hash comprimido puede variar entre toolchains, comparar hashes internos. Firma, instalación y runtime son garantías distintas.

## Diagnóstico local
```powershell
node tools/validate-catalog.mjs
node tools/doctor.mjs --json
node tools/validate-providers.mjs
```
El doctor es inspección local, no acredita invocación. Proveedor inválido de prueba: `node tools/validate-providers.mjs catalog/providers-invalid-included.json` debe fallar por coste desconocido. No conectar proveedores por diagnóstico. Antes de actualización/retiro comprobar destino, propiedad, versión, conflictos y recuperación. Sin cambios globales o publicación no autorizados.

Estado y evidencias: [roadmap](vscode-migration.md), [calidad](context-evaluations.md).

## Preflight de los tres clientes
Fecha de consulta: 2026-12-09. CLI estable publicada: 0.175.0 ([release](https://github.com/openai/codex/releases/latest)); hay prereleases 0.176.0-alpha, no convertirlas en requisito. Versiones instaladas de IDE/CLI/Desktop desconocidas. Instalar extensión oficial [openai.chatgpt](https://marketplace.visualstudio.com/items?itemName=OpenAI.chatgpt) en VS Code Stable. No reemplazar su CLI embebida.
```powershell
code --version
code --list-extensions --show-versions | Select-String '^openai\.chatgpt@'
codex --version
codex features list
codex exec --help
node tools/doctor.mjs --static --json
```
Registrar versión Desktop desde interfaz. Comparar selector de modelo y capacidades efectivas por cliente; no recopilar tokens, auth.json, historial completo o configuración privada. En proyecto confiable, seleccionar Auto/workspace-write con aprobación on-request cuando corresponda; permite edición y pruebas sin aprobación por cada archivo. Red y rutas adicionales solo por necesidad y autorización. No usar danger-full-access por defecto. No cambiar config global, sandbox de máquina o proxy automáticamente.

## Comandos nativos por superficie
- IDE: contexto de selección/archivo y /ide-context cuando expuesto; /goal para objetivo largo autorizado; /compact, /model, panel de agentes según versión. Mantener chat activo del proyecto, no duplicar hilos escritores.
- CLI: /subagents, /review, /compact, codex resume, codex review --uncommitted, codex exec --json o --output-schema según ayuda instalada. --strict-config cuando soportado. Exec usa consumo real y requiere autenticación autorizada; no añadir a gates obligatorios por defecto. No automatizar login.
- Desktop: proyecto local para misma carpeta, worktree para cambios aislados y browser/visualización si disponible. Cloud es otra superficie, no reproduce Windows automáticamente. Inspeccionar resultados y diffs; un worktree no protege servicios/DB compartidos.

C06: instalar perfiles y skills por proyecto con origen único (filesystem o plugin, no ambos), actualización y retiro por manifiesto y contenido; detectar colisiones y preservar configuración. Evaluar perfiles genéricos redundantes frente a agentes nativos antes de reducir. Mantener nueve especialistas. No autoactivar hooks, memorias, OTel, MCP ni flags experimentales; revisar y probar por necesidad. Fuentes: [IDE](https://learn.chatgpt.com/docs/ide/settings), [CLI](https://learn.chatgpt.com/docs/cli/reference), [modo no interactivo](https://learn.chatgpt.com/docs/non-interactive-mode), [permisos](https://learn.chatgpt.com/docs/agent-approvals-security).
