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
