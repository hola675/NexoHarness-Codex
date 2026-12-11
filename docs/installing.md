# Instalación, distribución y operación

## Primera distribución instalable: núcleo global 0.11.0
Descargar el artefacto NexoHarness-Global-Windows de una ejecución CI aprobada en GitHub Actions. El ZIP exterior de Actions contiene NexoHarness-Global-0.11.0-Windows.zip y su archivo .sha256; extraer ambos, verificar el ZIP interior con `Get-FileHash .\NexoHarness-Global-0.11.0-Windows.zip -Algorithm SHA256` y comparar con el checksum publicado. Extraer el ZIP interior en una carpeta local ordinaria fuera de los proyectos, por ejemplo D:\Herramientas\NexoHarness. PACKAGE.json identifica el commit fuente y SHA-256 por archivo. El checksum verifica integridad, no firma de editor.

Con Python 3.11+ ya disponible y Codex/VS Code cerrados, abrir NexoHarness.cmd; elegir P (preview) y después I (preview + confirmación de instalación) si no hay conflictos. Alternativamente, en PowerShell desde la carpeta extraída:
```powershell
.\NexoHarness.cmd preview
.\NexoHarness.cmd install
.\NexoHarness.cmd status
```
El lanzador también acepta update-preview, update, resume, rollback y remove; recuperación requiere --confirm-quiescent. No instala Python, Codex, Node, marketplace, MCP, hooks ni add-ons. Node es solo para diagnóstico; el núcleo instalable no requiere Node ni Git. No abrir la carpeta de distribución como proyecto Codex: contiene perfiles fuente de la instalación global. Si AGENTS.md/config.toml preexistían, revisar la integración manual descrita abajo antes de probar. No ejecutar como administrador.

Desde el repositorio fuente, `python tools/package-global.py --output <directorio nuevo> --smoke` construye la distribución desde HEAD comprometido, verifica todos los bytes y prueba el paquete extraído con la suite existente. La CI publica ZIP y checksum únicamente después de sus comprobaciones. Es candidato de instalación, no release estable: C05 real sigue pendiente.

## Candidato C15.1: 0.13.0-rc.2
Paquete construido desde el commit candidato `61c55a5f84e3ba1f776cb89b4589ac44277cfb08`, con 49 skills, 13 perfiles y 148 archivos. SHA-256 del ZIP: `8e786d1e482a40e34fdeccfab89198661f67168384a18322956d842058224d41`; smoke PASS y `runtimeCertified=false`. CI de MAIN 48723329220 PASS en Windows y Ubuntu. El preview contra la instalación existente mostró 5 reemplazos, 0 altas/bajas y `config.toml` preservado. El paquete se encuentra localmente en `C:\Users\Admin\AppData\Local\Temp\NexoHarness-C15_1-RC2.zip`; verificar el checksum antes de usarlo. Estos comandos se ejecutan desde una PowerShell independiente cuando VS Code y Codex estén cerrados:

```powershell
$packageRoot = 'C:\Users\Admin\AppData\Local\Temp\NexoHarness-C15_1-RC2.zip'
$archive = Join-Path $packageRoot 'NexoHarness-Global-0.13.0-rc.2-Windows.zip'
$expected = '8e786d1e482a40e34fdeccfab89198661f67168384a18322956d842058224d41'
if ((Get-FileHash -LiteralPath $archive -Algorithm SHA256).Hash.ToLowerInvariant() -ne $expected) { throw 'SHA-256 no coincide' }
$installRoot = Join-Path $packageRoot 'NexoHarness-Global-0.13.0-rc.2'
Expand-Archive -LiteralPath $archive -DestinationPath $installRoot
Set-Location $installRoot
python .\tools\install-codex-global.py status
python .\tools\install-codex-global.py update-preview
# Revisar el delta y confirmar preservación de config.toml antes de continuar.
python .\tools\install-codex-global.py update
python .\tools\install-codex-global.py status
```
No correr `update` mientras haya procesos activos. Esta actualización conserva configuración y archivos no administrados; no migra `hooks.json`, el handler `PostModelRequest`, Learning Ledger ni bases de datos. Runtime de Codex solo se evalúa en una sesión nueva.

## Candidato experimental 0.12.0 — cierre del núcleo

Artefacto separado `NexoHarness-Global-Experimental-Windows` de la rama `research/c09-language-benchmark`, disponible únicamente si su CI termina correctamente. Extraer `NexoHarness-Global-0.12.0-Windows.zip` y checksum, verificar SHA-256 y `PACKAGE.json` (versión, commit e inventario). Núcleo instalado: plantilla global AGENTS.md, 12 perfiles, 49 skills con 27 referencias y licencia MIT, configuración mínima de concurrencia si falta; utilidades de instalación/diagnóstico incluidas en la distribución pero no como capacidades nuevas de Codex. Sin MCP, hooks, plugins externos ni complementos instalados. No instalar ambas versiones simultáneamente; para una instalación gestionada 0.11.0, usar status/update-preview/update solo tras revisar el delta y cerrar escritores. Conservar paquete anterior para volver mediante actualización explícita desde su fuente; rollback solo recupera operación pendiente. No promover como estable: C05 inicial en VS Code favorable según evidencia local (90/90 archivos gestionados); comparación de eficacia y límites de runtime pendientes. Ver calidad. Mismos comandos y salvaguardas que la base.

## Instalación global de usuario (VS Code; CLI opcional)
Decisión operativa 2026-12-10: usar exclusivamente la extensión oficial VS Code; no instalar CLI independiente como requisito. La ruta de instalación y compatibilidad prevista se conservan; comandos CLI posteriores son referencias opcionales, no criterios de este piloto.
Ruta elegida por el usuario: una instalación para todos sus proyectos; no necesita privilegios de administrador. Cerrar sesiones activas de Codex y verificar que no haya otro escritor durante instalación o retirada. Python 3.11+; ejecutar desde el checkout revisado.
```powershell
python .\tools\install-codex-global.py preview
python .\tools\install-codex-global.py install
python .\tools\install-codex-global.py status
```
- Skills: HOME/.agents/skills (49 con referencias, incluida adaptación MIT y licencia en HOME/.agents/vendor).
- Perfiles: CODEX_HOME/agents (13 en el candidato actual); CODEX_HOME predeterminado HOME/.codex.
- AGENTS.md y config.toml globales: durante instalación crea solo si faltan. Si preexisten, preserva íntegramente; integrar manualmente la política de templates/vscode/AGENTS.md en instrucciones globales y el ajuste [agents].max_concurrent_threads_per_session = 4 en la tabla existente, sin duplicar encabezados ni cambiar permisos/modelo. El instalador no modifica credenciales, reglas, hooks, MCP, caché o sesiones. Para una instalación existente RC2, respaldar config.toml, cerrar VS Code/Codex y editar únicamente la tabla [agents], sustituyendo max_threads (alias legado) si existe; no duplicar claves ni tablas. Validar TOML antes/después y verificar que los demás valores son idénticos. El update administrado no cambia este archivo; el límite real se prueba en una sesión nueva.
- Manifiesto de propiedad: CODEX_HOME/nexo-harness/installed.json; SHA-256 de archivos creados, no secretos. Rechaza colisiones, enlaces/reparse points y archivos ajenos, incluso idénticos. No adopta instalaciones previas. Preview no escribe. Status comprueba bytes, no descubrimiento real.
- Detectar duplicados en selectores de ambos clientes; desactivar o retirar instalaciones antiguas del mismo catálogo solo tras revisar propiedad. No instalar además el plugin ni copias locales. No escanea ni cambia otros proyectos o plugins.
- Retirada: `python .\\tools\\install-codex-global.py remove`. Solo afecta archivos propios con huellas verificadas. Si existen archivos administrados editados o ausentes, se bloquea la operación completa para conciliación; no los sustituye ni elimina. Conserva configuración preexistente.
- Abrir sesiones nuevas en IDE y CLI; comprobar mismo usuario y CODEX_HOME, skills/perfiles y configuración efectiva. [Piloto](vscode-pilot.md) usa exclusivamente la instalación global, sin duplicar capacidades.
Los antiguos scripts install/remove-codex-agents.ps1 son herramientas históricas por proyecto, no la vía de instalación soportada. La fixture local permanece solo para regresión automatizada.

## Actualización y recuperación global
Con Codex CLI, VS Code y otros instaladores cerrados, revisar la nueva fuente antes de actualizar:
```powershell
python .\tools\install-codex-global.py status
python .\tools\install-codex-global.py update-preview
python .\tools\install-codex-global.py update
python .\tools\install-codex-global.py status
```
El plan informa archivos añadidos, sustituidos y retirados. Solo cambia el delta; si no hay diferencia, devuelve UNCHANGED. No modifica preferencias, modelo, permisos ni config.toml. Actualiza AGENTS.md únicamente si fue creado por el instalador, está registrado y conserva su huella esperada; las instrucciones preexistentes o modificadas por el usuario se preservan. Los archivos administrados con cambios del usuario o ausentes bloquean la actualización hasta conciliación. No hay opción force.

El único registro temporal operation.lock contiene snapshots del delta administrado y los manifiestos anterior/posterior. Se verifica antes de escribir, se publican archivos completos mediante staging en el mismo directorio y se verifica la generación final antes de eliminar el registro. Si se interrumpe una operación, consultar status y, solo tras comprobar que ningún proceso anterior sigue ejecutándose, elegir:
```powershell
python .\tools\install-codex-global.py resume --confirm-quiescent
# O bien, en vez de resume:
python .\tools\install-codex-global.py rollback --confirm-quiescent
```
Resume termina el cambio pendiente; rollback restituye el estado anterior de esa operación pendiente. No es historial de versiones ni revierte una actualización ya cerrada. Si el journal es incompleto, antiguo, o hay bytes inesperados en un destino/staging, preservar todo y conciliar manualmente. No borrar el lock para forzar una repetición. No se garantiza atomicidad de todo el conjunto, exclusión de escritores ajenos ni supervivencia de metadatos ante cualquier corte eléctrico. Requiere filesystem local compatible con hard links (NTFS habitual); no FAT/exFAT. Un solo escritor, mismo HOME/CODEX_HOME en todas las operaciones. No almacena configuración ajena, secretos ni historiales de sesión.

## Plugin y paquete
Marketplace repo-local .agents/plugins/marketplace.json apunta a plugins/nexo-harness. El marketplace queda como formato alternativo de distribución, no instalarlo junto con el catálogo global. La copia de caché no es fuente editable. CLI histórica verificada con CODEX_HOME aislado; Desktop fuera del alcance actual. No afirmar compatibilidad IDE por esa prueba.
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
El doctor es inspección local, no acredita invocación. Para detectar posibles duplicados del catálogo global frente a un proyecto, ejecutar desde el checkout revisado:
```powershell
node tools/doctor.mjs --static --json --global-discovery --project-root D:\Proyectos\MiProyecto
```
Sin --project-root solo inspecciona usuario. Lee encabezados de SKILL.md de las carpetas directas y existencia de perfiles por nombre; no inspecciona credenciales, sesiones, cachés de plugins ni ámbitos admin/system o carpetas anidadas. No modifica archivos. Un candidato duplicado requiere comprobar el selector real, no eliminar automáticamente. La plantilla global compactada se aplica en instalaciones nuevas y se actualiza en instalaciones administradas sin drift. Si AGENTS.md preexistía o fue editado, no se sobrescribe; integrar manualmente la política nueva tras revisión. No aumentar el presupuesto nativo de skills sin evidencia. Proveedor inválido de prueba: `node tools/validate-providers.mjs catalog/providers-invalid-included.json` debe fallar por coste desconocido. No conectar proveedores por diagnóstico. Antes de actualización/retiro comprobar destino, propiedad, versión, conflictos y recuperación. Sin cambios globales distintos del instalador explícitamente elegido ni publicación no autorizada.

Estado y evidencias: [roadmap](vscode-migration.md), [calidad](context-evaluations.md).

## Preflight de VS Code y CLI
Fecha de consulta: 2026-12-09. CLI estable publicada: 0.175.0 ([release](https://github.com/openai/codex/releases/latest)); hay prereleases 0.176.0-alpha, no convertirlas en requisito. Versiones instaladas de IDE/CLI desconocidas. Instalar extensión oficial [openai.chatgpt](https://marketplace.visualstudio.com/items?itemName=OpenAI.chatgpt) en VS Code Stable. No reemplazar su CLI embebida.
```powershell
code --version
code --list-extensions --show-versions | Select-String '^openai\.chatgpt@'
codex --version
codex features list
codex exec --help
node tools/doctor.mjs --static --json
```
Comparar selector de modelo y capacidades efectivas en IDE y CLI; no recopilar tokens, auth.json, historial completo o configuración privada. En proyecto confiable, seleccionar Auto/workspace-write con aprobación on-request cuando corresponda; permite edición y pruebas sin aprobación por cada archivo. Red y rutas adicionales solo por necesidad y autorización. No usar danger-full-access por defecto. No cambiar config global, sandbox de máquina o proxy automáticamente. Decisión operativa del usuario (2026-12-10): conservar su sesión actual sin aprobaciones rutinarias; ejecutar autónomamente dentro de alcance autorizado. No convertir acceso completo en default del instalador. Auto-review nativo es alternativa opcional cuando compatible (approval_policy = "on-request", approvals_reviewer = "auto_review"), distinta de never; puede consumir llamadas adicionales y no garantiza que nunca haya intervención. Ver calidad C10.2 y https://learn.chatgpt.com/docs/sandboxing/auto-review.

## Comandos nativos por superficie
- IDE: contexto de selección/archivo y /ide-context cuando expuesto; /plan para aclarar objetivos y /goal para trabajo largo elegido por el usuario; /compact, /model, panel de agentes según versión. Mantener chat activo del proyecto, no duplicar hilos escritores.
- CLI interactiva: /plan, /goal, /subagents, /review, /compact, /resume y desde terminal codex resume, codex review --uncommitted, codex exec --json o --output-schema según ayuda instalada. --strict-config cuando soportado. Exec usa consumo real y requiere autenticación autorizada; no añadir a gates obligatorios por defecto. No automatizar login.
- Git: usar worktrees desde CLI/editor cuando el aislamiento esté justificado. Un worktree no protege servicios/DB compartidos. Desktop y cloud no son dependencias ni targets certificados.

Goal en CLI interactiva/IDE: `/goal <objetivo>` para establecer, `/goal` para inspeccionar y controles nativos de pausa, reanudación, edición o cierre (p. ej. `/goal pause`, `/goal resume`, `/goal clear` si la superficie los ofrece). No son comandos de PowerShell ni requisitos de toda tarea. Verificar estado efectivo, mantener sesión y permisos; no reanudar automáticamente tras pausa del usuario. [Goal mode](https://learn.chatgpt.com/docs/long-running-work) y [comandos](https://learn.chatgpt.com/docs/developer-commands). El piloto verifica continuidad por superficie.

## Observación manual, sin hooks
Con un flujo JSONL UTF-8 de una ejecución CLI autorizada, suministrado por el usuario:
```powershell
python .\tools\summarize-codex-events.py "D:\ruta\ejecucion.jsonl"
```
También admite stdin binario UTF-8. En Windows, no usar redirección que convierta la salida a UTF-16. Si se captura la salida nativa, mantenerla fuera de Git y de carpetas sincronizadas; puede contener información privada. No guardar un flujo solo para usar la utilidad si basta la observación interactiva. El resumen no reproduce texto, rutas, IDs ni comandos del flujo; solo contadores y uso reportado. Conservar evidencia mínima en el registro existente si es material. Verificar por separado el exit code de Codex y la aceptación del trabajo. No iniciar ejecuciones con modelo únicamente para generar métricas sin autorización de presupuesto. [CLI JSONL](https://learn.chatgpt.com/docs/non-interactive-mode), [hooks](https://learn.chatgpt.com/docs/hooks), [OTel](https://learn.chatgpt.com/docs/config-file/config-advanced).

C06: instalación global nativa por usuario con origen único filesystem; verificación por manifiesto y contenido. Actualización incremental y recuperación del journal implementadas; conciliación manual de datos desconocidos y runtime todavía requieren verificación. Evaluar perfiles genéricos redundantes frente a agentes nativos antes de reducir. Mantener diez especialistas, incluida la especialidad SEO/GEO, sin duplicar responsabilidades. No autoactivar hooks, memorias, OTel, MCP ni flags experimentales; revisar y probar por necesidad. Fuentes: [IDE](https://learn.chatgpt.com/docs/ide/settings), [CLI](https://learn.chatgpt.com/docs/cli/reference), [modo no interactivo](https://learn.chatgpt.com/docs/non-interactive-mode), [permisos](https://learn.chatgpt.com/docs/agent-approvals-security).


## Complemento opcional Playwright CLI 0.1.25 (C11.1)
Aprobado por el usuario para evaluación e instalación local controlada, no incluido en CORE. Node >=20, Python 3.11+ y Chrome/Edge existente. Usar el script de una revisión validada (no @latest). Desde la distribución nueva o checkout revisado:
```powershell
python -B .\tools\playwright-addon.py preview
python -B .\tools\playwright-addon.py install
python -B .\tools\playwright-addon.py status
python -B .\tools\playwright-addon.py smoke
python -B .\tools\playwright-addon.py enable
```
Destino: CODEX_HOME/nexo-harness/addons/playwright-cli (por defecto HOME/.codex). install requiere destino inexistente, adquiere únicamente las dependencias fijadas de npm con TLS y sin lifecycle scripts, no descarga navegador ni cambia PATH/config global. Si falla, no sobrescribir: inspeccionar el destino pendiente y logs npm propios, resolver causa y mover el directorio fallido fuera del destino únicamente si no quedan procesos escritores. No desactivar TLS. El manifiesto de huellas es distinto del CORE. status verifica archivos; smoke ejecuta fixture loopback con viewport/teclado/dos pestañas/recarga/cierre, no certifica accesibilidad completa. enable requiere smoke PASS y raíz predeterminada; crea una skill adaptadora separada en HOME/.agents/skills/nexo-playwright-local, sin instalar skill upstream. Se descubre en chat nuevo de VS Code. disable retira solo dicha skill si su huella coincide; no borra paquetes, sesiones, perfiles ni cachés. No usar npm global ni Codex CLI independiente. Los 49 skills/13 perfiles del candidato actual se conservan; con descubrimiento opcional puede aparecer un skill adicional.
Uso desde cualquier proyecto (ajustar CODEX_HOME si personalizado):
```powershell
$pw = "$env:USERPROFILE\.codex\nexo-harness\addons\playwright-cli\nexo-playwright.py"
python -B $pw run --session ui-check-01 open http://127.0.0.1:8000/
python -B $pw run --session ui-check-01 resize 390 800
python -B $pw run --session ui-check-01 snapshot --depth=3
python -B $pw run --session ui-check-01 close
```
Servidor de aplicación debe estar iniciado y autorizado; usar puerto real. Una sesión por escritor/tarea, no reutilizar nombre cerrado. Solo loopback y mismo origen para navegación explícita. Config explícita al abrir, perfil temporal propio en disco por sesión (no se reutiliza; se retira tras cierre correcto), no attach, perfiles personales, file://, run-code, comandos de instalación o limpieza global; eval limitado al contexto de página. Restricciones de origen no son sandbox de red (incluidos redirects); no usar sitio no confiable ni datos privados. No añadir hooks ni MCP. Artifacts propios en sessions/<nombre>/output; conservar solo evidencia necesaria. Si error o timeout, conciliar el estado y cerrar sesión exacta; no reenviar acción de efecto incierto. La salida de error queda en archivos command-*.out/.err propios; no subir datos privados. Si close no confirma cierre o el perfil sigue bloqueado, conservar perfil y estado; no eliminar ni terminar procesos globalmente. CI Windows 48620656914 y CORE CI 48620657066 PASS en cbe9d83d855d0c552e17e0ced2e0d22376a66ef7. Usar script de esa revisión (blob Git 732f005858c6285b5e86ccc7b09c13dcb75af4a9); instalación local autorizada, activación bloqueada hasta smoke local PASS. enable/disable no probados en esta CI. C11.1d: usuario reportó instalación global y smoke PASS en su Windows con Node v26.12.1, 196 archivos, Chrome existente y enable/discovery true. No reinstalar si ya se encuentra gestionado. C11.1e: descubrimiento efectivo y open/snapshot/close sobre fixture loopback PASS reportados en nueva sesión. Complemento opcional operativo, no reinstalar; disable y consumo siguen pendientes. Transferir el script a archivo temporal exclusivo, comprobar blob Git antes de promover y en destino final; si transferencia vacía o corrupta, no ejecutar ni sobrescribir evidencia. No afirmar ahorro por diseño.


## Observabilidad global de usuario (diseño C10.4d.3; no instalable todavía)
No crear bases, hooks o configuraciones por proyecto. Complemento opcional propuesto en CODEX_HOME/nexo-harness/addons/observability, Python estándar + SQLite local, separado del manifiesto CORE; una sola instalación por perfil de usuario. PostModelRequest es candidato inicial, no certificado en IDE. Capa de usuario CODEX_HOME/hooks.json solo tras aceptación explícita de captura global, prueba sintética, revisión de conflictos y confianza nativa; no tocar hooks ajenos ni usar bypass, no cambiar Auto Approve/modelo, no activar OTel por defecto. Hooks de usuario pueden cargarse en proyectos no confiables: excluir espacios sensibles y no capturar texto ni rutas crudas. Sin daemon ni tráfico externo; métricas numéricas y pseudónimos mínimos, retención y tamaño acotados; disable reversible y preservación de datos propios hasta decisión explícita de retirada. No hay instrucciones de instalación aún; consultar estado y contrato en context-evaluations.md.


## C10.4d.4 / C11.2a — prototipos globales, todavía no activar
Recolector: tools/observability-collector.py init --allow-root <raíz autorizada> (disabled por defecto), report --days 7; collect recibe evento JSON por stdin, sin salida ni hooks registrados. No editar enabled para uso real antes de CI, revisión de privacidad/ACL, esquema y confianza de hook. SQLite y settings fuera de proyectos. CBM: tools/codebase-memory-addon.py acquire, status, configure --scope <directorio autorizado>, fragment --scope <directorio autorizado>; usar revisión que pase CI, destino exclusivo, no reinstalar encima de un fallo, no ejecutar instalador upstream. fragment es propuesta JSON de configuración global Codex deshabilitada, no configuración escrita. Revisar y trasladar a TOML únicamente después de aceptación y sin sobrescribir tablas ajenas. Una caché por usuario, raíces autorizadas, sin indexación automática ni UI. No activar ni indexar código real mientras CI/configuración y prueba de grafo/MCP pendientes. No Codex CLI independiente. Ver calidad y roadmap.


### Migración limpia de Codebase Memory (C11.2b)
Instalación global única, no por proyecto. Antes de retirar una versión previa, verificar candidato nuevo, inventariar únicamente comandos/rutas de CBM, origen del paquete, registros MCP exactos, integraciones generadas por CBM, cachés y procesos. No ejecutar un instalador automático de terceros. Si existe versión anterior, usar desinstalación documentada para esa versión con preview y revisar el diff antes de aplicar; preservar configuración, perfiles y habilidades de NexoHarness, otros clientes y MCP, documentos de usuario/ADR y código. Eliminar solo binarios y cachés generadas de la instalación previa identificada y autorizada; no borrar toda .codex, .agents, .cache, node_modules, repositorios ni procesos por patrón. Si una sesión usa el daemon antiguo, cerrarla de forma normal; no terminar procesos ajenos. Mantener copia recuperable de configuración exacta, no credenciales en informes. Si nuevo candidato falla, no retirar el anterior. Tras validar CI y smoke, usar único registro global nexo-codebase-memory con alcance autorizado; revisar herramientas permitidas, cache, exclusiones, límites y ausencia de auto-index/watch/UI; no crear hooks o skills upstream. Pendiente aceptación gráfica y MCP; no instalar todavía desde revisión no validada.

C11.2d: el inventario de usuario identifica %LOCALAPPDATA%/Programs/codebase-memory-mcp (EXE + install.ps1 y PATH), sin origen/versión confirmados. No ejecutar su desinstalador desconocido ni retirar todavía. La CI prueba caché nativa y CBM_RUNTIME_DIR propio bajo perfil; no alterar ACL de ancestros para forzar aceptación. Usar el mismo entorno de caché/coordinación en CLI y registro MCP. Si falla la nueva ruta, conservar la evidencia y revisar compatibilidad antes de migrar.

C11.2e: CI 48648766493 PASS en adquisición/configuración y propuesta global deshabilitada. Se prepara prueba MCP real en CI sintética; no retirar instalación anterior hasta smoke PASS y prueba local de candidato. No usar configuración `enabled=true` antes de verificar alcance, herramientas y limpieza. La prueba no exige CLI independiente de Codex.

C11.2f.2: CI 48651765742 confirma MCP_GRAPH_PASS y MCP_FRONTEND_CLOSE_PASS. El código 1 de daemon status con «daemon: not running» es el contrato upstream v0.13.0; se corrige comprobación exacta. Preparación local del nuevo candidato en destino exclusivo permitida sin retirar el antiguo: acquire/status/configure con fixture explícito/fragment disabled. No ejecutar instalador antiguo ni activar hasta CI final y prueba local. Eliminar exclusivamente instalación y PATH identificados después de descubrimiento y uso de nuevo MCP; mantener copia recuperable temporal hasta aceptación, sin borrar datos de origen incierto. Una raíz autorizada inicial, no disco o home completos; múltiples raíces requieren diseño adicional.


## Lote global C12.2/C13.1 (2026-12-10)
La preparación local CBM pasó según usuario; no repetir acquire. Usar fragment con scope sintético existente, revisar y añadir únicamente la tabla global nexo-codebase-memory, respaldo y validación TOML, habilitar solo esa tabla y abrir nueva sesión. Verificar herramientas/consulta sintética, luego retirar únicamente antigua carpeta confirmada y PATH exacto con respaldo hasta aceptación. No convertir scope sintético en disco completo. config/optional-docs-mcp.toml contiene tres propuestas deshabilitadas; comparar por URL y herramientas con catálogo efectivo para evitar duplicar, integrar solo tablas faltantes y habilitar individualmente tras smoke público; sin clave en texto ni instalador upstream. tools/learning-ledger.py init, report --limit 10; add --curated recibe JSON pequeño explícitamente abstraído por coordinador; review exige estados en orden y referencia de evidencia. Instalar fuera de proyecto, no crear skill/hook todavía, no importar transcripciones; revisar ACL y CI. tools/observability-collector.py init --allow-root <scope sintético> permanece disabled hasta revisar hook y datos reales. No activar Context Mode setup ni Gateway; no instalar QMD/Serena/Inspector por defecto. CORE 0.12.0 permanece congelado.


## Nexo Context Output — complemento candidato 0.1.0 (RC5)

Nota de portabilidad: CPython [#157671](https://github.com/python/cpython/issues/157671) documenta diferencias de ctime entre stat y fstat en Windows. La corrección compara identidad y modificación comunes entre APIs y conserva ctime dentro de cada API; pendiente CI. No es un sandbox contra escritores hostiles.
Fuente propia: tools/context-output.py, Python 3.11+ estándar. No instala dependencias ni modifica CORE/config/hooks automáticamente. Incluido como fuente/utilidad en el ZIP, no como MCP registrado ni archivo administrado del perfil. Inspiración: [RTK](https://github.com/rtk-ai/rtk), [Context Mode](https://github.com/mksglu/context-mode), [Headroom](https://github.com/headroomlabs-ai/headroom); no se copia código upstream ni se intercepta tráfico. Protocolo candidato [MCP stdio 2025-11-25](https://modelcontextprotocol.io/specification/2025-11-25/basic/transports), lifecycle y tools; pruebas sintéticas, interoperabilidad IDE pendiente. No es un sandbox ni un filtro de secretos.

Usar primero flags nativos concisos. Si existe un log autorizado y no sensible, cerrado por su escritor, en un directorio dedicado fuera de proyectos, ejecutar desde el paquete verificado: `python -B tools/context-output.py --root D:/Ruta/ArtefactosAutorizados view build.log --budget 3000`. Para coincidencias literales usar `--mode match --needle ERROR`; para recuperar detalle `--mode range --start 100 --column 1 --sha256 <hash observado>`. El resultado identifica SHA-256, bytes, líneas omitidas y cursor; no cambia el original ni afirma PASS. Capturar y conservar exit code del comando productor por separado. No introducir logs sensibles, credenciales, datos reales de clientes ni transcripciones; no colocar la raíz en HOME, repositorios completos o directorios de credenciales. No copiar proyectos ni abrir logs ajenos. No subir logs a GitHub.

Después de CI, para una prueba MCP opcional, situar el script verificado en un destino global estable autorizado (CODEX_HOME/nexo-harness/addons/context-output), comprobar hash y ejecutar las pruebas desde la distribución; no sobrescribir archivos existentes no conciliados. Preparar directorio de artefactos sintéticos dedicado con permisos de usuario y sin escritores. Revisar config/optional-context-output.toml, sustituir rutas absolutas de Python, script y directorio, integrar manualmente una sola tabla sin cambiar otras configuraciones. La propuesta viene disabled; activar únicamente para la prueba autorizada con sesión nueva. Verificar tools/list, llamada positiva y rechazo de ruta fuera de scope; deshabilitar si el cliente no negocia la versión soportada. No usar el MCP como vía para eludir permisos nativos. Conservar datos y otros MCP; retirada por su tabla/archivo propio solo tras revisar consumidores. No agregar hooks, cache, daemon, índices ni nuevos servicios.

Context Output 0.2.0: `view result.json --mode json --pointer /items/0` uses [RFC 6901](https://www.rfc-editor.org/rfc/rfc6901.html); exact numbers are returned as strings with kind number, large containers as descriptors, duplicate keys rejected. `view changes.diff --mode diff` indexes candidate headers of [Git patch format](https://git-scm.com/docs/diff-format), without applying or interpreting the patch; recover raw lines by SHA-256/range, use Git for final review. Both use the same MCP tool. No automatic registration.


Ledger 0.3.0 candidato conserva esquema v2. `retrieve --target installer --query rollback --limit 5` devuelve observaciones vigentes validadas/propuestas/resueltas con referencias y balance; `mine --limit 10` prioriza componentes según señales de fallo/corrección/mejora vigentes. Consultas read-only; referencias distintas no prueban independencia. No registrar lecciones como instrucciones ni asumir causalidad. Migración real y registro MCP pendientes del bloque final.


Ledger 0.4.0 candidato: esquema v3 aditivo en la misma base SQLite; `migrate` explícito respalda v1 o v2 antes de migrar, conserva observaciones, referencias y revisiones. `propose --curated` recibe JSON acotado con target, author, baseline (commit completo), observations (IDs validados vigentes), affected_components, risk, change, acceptance y rollback. `proposals --state draft --limit 5` consulta; `proposal-event` registra transición con estado esperado, actor, revisión y referencia. Estados draft/reviewed/implemented/verified, rejected/superseded/regressed. Evidencia modificada bloquea revisión/implementación; revisión y verificación exigen etiquetas de actor distintas, pero no autentican identidades ni prueban CI. Solo registra, no escribe código, no ejecuta cambios ni concede autoridad. Migrar y activar únicamente en la instalación final autorizada.


Ledger 0.5.0 / Nexo Learning MCP candidato: `python -B tools/learning-ledger.py --root <directorio-autorizado> mcp` sirve consultas stdio (2025-11-25) sobre una base existente v3. `learning_query`: retrieve/mine/proposals, máximo diez filas y 12000 bytes de contenido JSON antes del envoltorio MCP; si excede el límite se omiten filas completas y se informa. `learning_record` solo aparece con `--allow-drafts` explícito: observe/propose, curated=true, referencias depuradas. No expone review, proposal-event, init, migrate ni ejecución. Configuración `config/optional-learning-mcp.toml` deshabilitada y lectura por defecto; instalación/activación final autorizada, no sustituir otras tablas. Identidades declaradas no autentican revisión; nunca enviar transcripciones, secretos o datos de clientes. La interfaz visual de V1-C permitirá revisar la topología y los cambios con autorización humana explícita; no habilita escritura automática desde MCP.


### Control Center 0.1.0 (V1-C1)
Vista local estática de solo lectura, sin servidor ni red. Desde la raíz fuente autorizada y verificada, `python -B tools/control-center.py --source . --format html --output D:/RutaAutorizada/nexo-center.html` genera un archivo nuevo (no sobrescribe). Abrirlo manualmente en navegador. `--format json` exporta la proyección estructurada. `--ledger <directorio-autorizado>` opcional: solo una base existente, esquema v3, lectura de metadatos de hasta 50 propuestas; no exporta lecciones, texto de propuestas ni referencias privadas. Una base v1/v2 no se migra; informa el estado. No introducir datos reales en informes compartidos. Fuentes fijas, huellas SHA-256, declaraciones AST sin ejecutar los módulos; no afirma call graph ni uso en runtime. Las relaciones y filtros del panel muestran una instantánea, no actividad en vivo. C2 añadirá la revisión de propuestas con control explícito del usuario; C3 salud y métricas. El paquete incluye el código, plantilla y pruebas; instalación y aceptación global se reservan a V1-E.


### Control de propuestas V1-C2 (candidato)
Ledger 0.6.0 amplía la misma base a v4 mediante `migrate` explícito y respaldo v1/v2/v3. `python -B tools/control-review.py --source . --ledger <directorio-autorizado> --proposal <id-completo>` abre una sesión bajo demanda en 127.0.0.1, imprime URL privada de un solo uso y termina al registrar una decisión o expirar/cancelar. El operador revisa propuesta, estado, versión, evidencias depuradas, criterios y recuperación. Para una implementación, Git local verifica commits y muestra diff textual acotado; una propuesta de plan no equivale a aprobación de código. No se permiten aprobaciones de diffs truncados, binarios o no disponibles. Se comprueba la huella del objeto y evidencia antes de guardar; el registro incluye etapa, revisión, decisión, huella del diff, etiqueta local y fecha. La etiqueta no autentica identidad humana ni reemplaza autorización o CI. La decisión no cambia estado de agente, no fusiona ni ejecuta código; MCP no expone esta escritura. La vista offline 0.2.0 muestra el último registro como histórico no revalidado. No publicar la URL ni exportar datos sensibles. Instalación y migración reales se reservan a V1-E.

El panel no se inicia automáticamente. La regeneración del grafo en V1 es una lectura local completa de sus fuentes acotadas; la actualización incremental se difiere. La sesión de revisión usa loopback y expira tras diez minutos nominales o una decisión, no autentica personas ni protege frente a procesos locales con acceso a los mismos archivos. No registrar la URL ni iniciar agentes residentes; al cerrar el panel offline no queda un servidor de interfaz.


### Observability / Control Center V1-C3a
`python -B tools/control-center.py --source . --observability <directorio-métricas-autorizado> --days 7 --format html --output <nuevo.html>` añade instantánea de intentos y tokens reportados con tablas por rol/día UTC y gráfico diario. No leer identificadores de sesión o workspace en esta proyección; las sumas se guardan como decimales exactos, null significa no disponible, los subconjuntos no se suman al total. Días ausentes no son cero actividad; no inferir cuotas, hilos activos o duración. `--check-databases` añade quick_check y foreign_key_check acotados en bases explícitas, sin migración; no es integrity_check completo. Doctor --global-discovery compara scripts propios conocidos contra la fuente (no autentica ni certifica), detecta cabeceras MCP propias sin leer valores efectivos. Observability 0.2.0 sigue usando esquema v1 y acepta settings 0.1.0. Sin daemon ni IA residente. Refresco temporal, gestión global y resolución de handler histórico pendientes; activar únicamente en V1-E.


### Control Center 0.4.0 y gestión de captura (V1-C3b)
`python -B tools/control-live.py --source . --observability <directorio-autorizado> --ledger <directorio-autorizado> --days 7` inicia una sesión temporal HTTP solo en 127.0.0.1, con URL privada; los directorios de datos son opcionales. Abrir manualmente la URL. Refresco manual por defecto; opcional cada 15 segundos solo cuando la pestaña está visible, recarga la instantánea completa y reinicia filtros. No polling del modelo, no servidor permanente, ni acceso de escritura a bases. Cerrar desde el botón o Ctrl+C; si se cierra la pestaña, el servidor caduca tras 120 segundos sin peticiones válidas; máximo nominal de 60 minutos. La URL no autentica personas ni protege frente a procesos locales con acceso a archivos. No compartirla. El panel offline sigue disponible.
`observability-collector.py --root <directorio> capture-status` devuelve huella de settings, estado y schema sin exponer rutas. `set-capture --state disabled --expect-sha256 <huella> --confirm-quiescent` deshabilita captura sin tocar datos ni hook; habilitar requiere además `--confirm-hook-reviewed`. Solo en ventana exclusiva, sin otros escritores ni hooks ejecutándose, raíz privada con ACL revisadas: respaldo exacto de settings, temporales exclusivos, reemplazo y comprobación de bytes; lock advisory, no exclusión frente a editores externos. Windows hereda ACL del directorio para los archivos nuevos; comprobar antes de usar. Lock residual implica conciliación manual, no reintentar automáticamente. Cambia solo enabled; no instala, habilita ni confía hooks de Codex, no altera permisos del modelo. En V1-E verificar primero el handler histórico y su ruta, migrar/gestionar instalación en V1-D. No activar captura real durante construcción.


### V1-D1 — Código propio administrado globalmente
El instalador existente amplía su inventario fijo con archivos de ejecución propios bajo `CODEX_HOME/nexo-harness/runtime/`: Context, Learning, Observability, Control Center/Review/Live y fuentes mínimas del grafo (catálogos, manifiesto, cuatro workflows y propuestas MCP deshabilitadas). Mismo `installed.json`, delta, SHA-256 y journal de CORE. No se duplica un checkout, no se instala otro agente ni skill. `preview`/`update-preview` informan `runtimeFiles`; `status` informa `runtimeFilesTracked`. La copia instalada del Control Center puede leer su propia raíz runtime. Invocar Python con `-B` (sin caché bytecode en raíz administrada). No copiar datos al runtime: SQLite, settings, salt y complementos históricos siguen fuera de este inventario. No adoptar archivos ajenos; archivos/directorios inesperados bloquean cambios. No borrar carpetas recursivamente. `remove` conserva datos y bloquea consumidores MCP/hooks identificables; requiere conciliación previa de consumidores, no prueba ausencia de referencias externas. D2/D3 completarán configuración MCP y handler histórico con salvaguardas explícitas. D1 no registra ni activa nada y no migra bases. Doctor reconoce las nuevas claves del manifiesto. Se mantiene el paquete previo para revertir un update cerrado; rollback del journal solo recupera operaciones pendientes.


### V1-D2 — Administración nativa de MCP propios (candidato)
`python -B tools/manage-own-mcp.py status` desde fuente/distribución verificada. Usa las tablas globales nativas `mcp_servers` ([documentación oficial](https://learn.chatgpt.com/docs/extend/mcp), [referencia](https://learn.chatgpt.com/docs/config-file/config-reference)). Solo reconoce `nexo-context-output` y `nexo-learning`. Operaciones `register`, `enable`, `disable`, `remove` con `--server <nombre>`; sin `--apply` son previews. Registro siempre deshabilitado; enable requiere runtime administrado íntegro, directorio privado existente `CODEX_HOME/nexo-harness/artifacts/context-output` (solo logs depurados explícitamente autorizados) o `addons/learning` con schema v4. Learning por defecto solo consulta; `--allow-drafts` explícito solo en enable de Learning. No se crean datos ni se migran implícitamente.
Si config.toml es propiedad CORE, ejecutar primero `release-config` en preview y luego apply autorizado: conserva todos sus bytes, elimina solo la clave de propiedad del manifiesto, incluso si el usuario editó config (se informa drift previo), y CORE ya no lo retira. No adopta configuración previa. Cada cambio requiere cerrar Codex/VS Code y otros escritores, revisar ACL privadas de configuración, estado y datos, conservar respaldo local privado si necesario y aprobar el preview exacto: añadir `--apply --expect-config-sha256 <hash> --expect-manifest-sha256 <hash> --confirm-quiescent --confirm-private-acl`. El gestor conserva bytes fuera del bloque y compara el TOML semántico ajeno; marcadores/huellas detectan drift accidental, no autentican propietario. Conflictos, tablas inline incompatibles, marcadores editados o TOML inválido bloquean; no adoptar ni reescribir automáticamente. No imprimir valores de configuración o credenciales, no guardar copias completas adicionales; un temporal privado contiene los bytes necesarios para reemplazo de un archivo y se consume en éxito. En Windows el temporal hereda ACL del directorio, revisar ACL efectiva antes de aplicar. `mcp-config.lock` advisory contiene solo hashes y operación; si persiste, detener ambas herramientas y conciliar hashes/temporal localmente sin borrar a ciegas. No garantiza exclusión de escritores externos ni recuperación automática de esta operación. Doctor detecta el lock sin leerlo. Tras enable abrir sesión nueva y verificar descubrimiento real durante V1-E. No modificar otros MCP, modelo, permisos ni hooks.
