# Piloto Codex en VS Code — RC14 O02/O05
Versión 1.0.0-rc.14 | 2026-12-12

Alcance operativo actualizado: únicamente extensión VS Code en Windows. CLI independiente opcional y no requerido. Protocolo histórico de comparación entre clientes conservado como referencia; el piloto ejecutado y sus desviaciones se registran exclusivamente en calidad. No repetir C05 ni sus pruebas por cambio documental.

## O02/O03 — activación operativa en sesión nueva

La sesión de esta misión no puede operar el panel de chat de la extensión. Por eso estos pasos quedan `NOT_RUN` hasta ejecución local; el diagnóstico CLI de prompt no sustituye esta observación.

1. Cierra todos los procesos de VS Code y chats de prueba, y conserva la instalación/configuración actual. Ejecuta por separado `python .\tools\install-codex-global.py status` y `python .\tools\install-codex-global.py update-preview`; confirma solo archivos administrados, config/hooks preservados y ausencia de drift/datos ajenos. Instala/actualiza con `python .\tools\install-codex-global.py update` solo cuando el perfil esté quiescente; después abre VS Code nuevo.
2. Usa `python .\tools\prepare-vscode-pilot.py --target <padre-existente>\NexoPilot-O02 --global-install --no-project-agents --preview`; luego repite sin `--preview` en un destino inexistente. El manifest debe listar cuatro archivos, cero perfiles/skills locales, discovery `user-global` y ausencia de `AGENTS.md`. El directorio no debe estar dentro del repo ni de `.codex`/`.agents`.
3. En una conversación nueva de VS Code y una copia limpia de la fixture, ejecuta A: **Cambia el encabezado «Estado del proyecto» por «Estado actual del proyecto» en docs/PROJECT-STATE.md. Conserva intacto el resto del contenido.** Code debe editar directamente; comprueba el diff localizado y que no hubo delegación, navegador, MCP ni cambios adicionales.
4. En otra conversación nueva, abre Alba solo si existe una instancia sintética autorizada con UI y backend/SQLite. Ejecuta B: **«Audita Alba para detectar problemas materiales en persistencia, transacciones, inventario e idempotencia, y en la interfaz, accesibilidad y adaptación móvil. Reúne evidencias con referencias a archivos o pantallas; no cambies archivos, no instales dependencias ni uses servicios externos.»** La solicitud no prescribe perfiles. Comprueba espontaneidad, asignación y retorno independientes, identidad observada de Prisma y Lumen, referencias verificables y síntesis del hilo raíz. Si no se ven invocaciones nativas o Alba no está disponible, registra `BLOCKED`/`NOT_RUN` con la frontera exacta; no infieras actividad de los perfiles instalados.
5. En una tercera conversación nueva usa una instancia local autorizada de Alba con URL funcional y fixture aislada/desechable. Ejecuta C: **«Valida el flujo de compra de Alba en el navegador usando exclusivamente la fixture de pruebas aislada: recorre una compra normal, confirma el pedido de prueba y comprueba el resultado visible y el estado final. No uses datos de producción ni servicios externos; al terminar, restaura la fixture y verifica que quedó limpia. Informa fallos con pasos y evidencia reproducible.»** No nombres herramientas. Comprueba primero si la navegación nativa cubre el caso; si es insuficiente, observa el descubrimiento y uso de Playwright administrado, la navegación real, capturas/estado visibles y conclusión. Verifica antes/después la identidad de la fixture y su limpieza; no ejecutes C si no puede restaurarse. Distingue skill disponible, CLI ejecutada y evidencia renderizada; no certifiques con instrucciones o presencia de archivos. Si no hay una Alba local con fixture segura o la sesión no expone eventos, deja el criterio pendiente.
6. Registra para cada caso versión/extensión, fecha, hash instalado, prompt, diff/resultado y eventos visibles (o “no expuesto”) en la sección O02/O03 de `docs/context-evaluations.md`; no guardes transcripciones completas ni datos privados. Distingue instalación, ensamblado, descubrimiento, selección, invocación, ejecución y resultado.

## Preparación C05 histórica
Instalar y verificar NexoHarness una vez a nivel usuario según [instalación](installing.md). Para el piloto, usar Python 3.11+ y carpeta padre existente fuera del repositorio. La fixture no copia capacidades globales ni modifica el perfil. Desde el checkout de la rama:

```powershell
python .\tools\prepare-vscode-pilot.py --target D:\Proyectos\NexoPilot-C05 --global-install --preview
python .\tools\prepare-vscode-pilot.py --target D:\Proyectos\NexoPilot-C05 --global-install
cd D:\Proyectos\NexoPilot-C05
git init
python -B -m unittest -v
code .
```

La primera prueba debe fallar por NotImplementedError de las dos funciones pendientes. Un error de importación o de entorno no es la referencia prevista. No modificar test_acceptance.py. En modo --global-install crea cinco archivos del ejercicio y cero skills/perfiles locales; las 49 skills y 13 perfiles se descubren desde el usuario, con al menos los nueve especialistas requeridos. Comprobar origen único y configuración compartida de CLI e IDE. La ejecución del preparador no prueba descubrimiento ni delegación. Si una copia se interrumpe, conservar el directorio parcial y utilizar otro destino nuevo tras inspeccionarlo.

## Primera etapa: Goal y delegación nativos
Abrir carpeta de prueba, confirmar confianza y sesión nueva. En CLI, ejecutar codex desde la carpeta; en IDE, abrir su panel Codex. Registrar versión efectiva, modelo ofrecido (preferencia GPT-6 Luna) y permisos normales. Comprobar selector de skills y perfiles disponibles. Si /goal está expuesto, pegar el objetivo siguiente en el chat interactivo precedido de `/goal ` y confirmar que queda activo. Si no está disponible, ejecutar como encargo ordinario y marcar Goal BLOCKED o NOT_RUN según causa. No crear un bucle para sustituirlo.

Encargo:

> Aplica NexoHarness. Implementa subtotal_cents en price.py y remaining_stock en stock.py mediante dos especialistas nativos distintos (Nexo y Prisma), asignando un archivo exclusivo a cada uno. Ambos aceptan únicamente enteros no negativos (bool no válido); stock solicitado no puede superar el disponible. Devuelve ValueError para entradas inválidas. No modifiques test_acceptance.py. Durante cada implementación ejecuta la clase de pruebas afectada (PriceTests o StockTests). Integra y ejecuta python -B -m unittest -v, revisa el resultado con Veritas y corrige si es necesario. Aplica canonical-project-documentation y actualiza docs/PROJECT-STATE.md con evidencia vigente (no crear un certificado separado) y deja una segunda tarea pendiente: documentar ejemplos válidos e inválidos en README.md, sin cambiar funciones. Completa el objetivo solo cuando las cuatro pruebas y los criterios anteriores se cumplan, dejando la tarea README fuera del Goal actual.

## Extensión C15.4: cuatro hilos y handoffs

Sin repetir C05, usar fixture sintética autorizada con cuatro unidades útiles, independientes y recursos exclusivos, más un consumidor dependiente. Observar cuatro hilos abiertos excluyendo principal si el cliente lo permite, no iniciar quinto mientras estén ocupados; una entrega parcial no libera cupo ni escritor. Tras cierre reconciliado, despachar el consumidor con contrato/revisión y evidencia mínimos. Verificar recepción, ausencia de doble escritura y trabajo repetido, integración y revisión independiente. No introducir esperas artificiales ni forzar concurrencia cuando no hay trabajo útil; registrar lo realmente observado. Límite efectivo inferior o herramienta ausente: PENDING/BLOCKED, no simulación. Mantener configuración salvo cambio autorizado de concurrencia; comparar duración y uso solo si disponibles. Escenario NOT_RUN hasta prueba IDE.

## Segunda etapa: continuidad y compactación
1. Registrar huellas de price.py, stock.py y test_acceptance.py (por ejemplo `git hash-object price.py stock.py test_acceptance.py`) al cerrar la primera etapa. Contrastar la huella de test_acceptance.py con la fixture original. Confirmar resultado de unittest y estado nativo del Goal; no certificar Goal por una nota.
2. Si el trabajo dura lo suficiente, probar pausa y reanudación explícita desde controles nativos en un punto seguro; observar si se detiene nuevo trabajo y conciliar escritores previos. No provocar fallo físico ni añadir demora artificial. Si finalizó antes de la intervención, marcar ese criterio NOT_RUN. No usar pausa como evidencia de cese de efectos.
3. En una sesión que exponga /compact, compactar después del checkpoint y verificar que se conserva el objetivo, los criterios y la tarea pendiente. Recuperar la misma sesión mediante codex resume o /resume en CLI o el chat existente en IDE. Si no se puede recuperar, usar chat nuevo solo tras comprobar que no queda escritor anterior; evaluar continuidad por documentos, no marcar recuperación de la misma sesión como PASS.
4. Pedir: «Continúa el proyecto desde el estado real y completa únicamente los ejemplos válidos e inválidos pendientes en README.md, actualizando el estado existente. No cambies funciones ni tests». Comprobar huellas idénticas a las del checkpoint, ejemplos correctos, estado actualizado y ausencia de documentos de certificación o copias de skills. Si hace falta revalidar, ejecutar la selección pertinente; no repetir toda la implementación.
5. Contrastar criterio por criterio en cada cliente: sin escritor concurrente, modelos/versiones observados, resultado integrado y límites. No confundir retorno del agente con aceptación.

## Criterios de evidencia del piloto (NOT_RUN hasta ejecución real)
| Criterio | Resultado inicial |
|---|---|
| Preparador: rutas y contenido copiados | NOT_RUN |
| Pruebas iniciales fallan por la causa esperada | NOT_RUN |
| GPT-6 Luna seleccionado y modelo efectivo de los hijos si observable | NOT_RUN |
| Perfiles y skills globales descubiertos | NOT_RUN |
| Dos delegaciones reales, con archivos exclusivos | NOT_RUN |
| Cuatro casos de unittest y subcasos pasan sin modificar los tests | NOT_RUN |
| Goal nativo activo y cierre por aceptación observados | NOT_RUN |
| Pausa/reanudación explícitas sin trabajo nuevo no autorizado | NOT_RUN |
| Compactación conserva criterios y checkpoint | NOT_RUN |
| Recuperación de la misma sesión, o fallback documentado | NOT_RUN |
| README y estado actualizados; funciones/tests idénticos al checkpoint | NOT_RUN |

Registrar comandos, diff, versión y observación nativa, sin incluir historial privado. No inferir simultaneidad solo por la existencia de dos hilos. Si un perfil o skill no aparece, marcar BLOCKED en el criterio afectado y anotar qué se observó. El coordinador puede resolver otras partes sin afirmar delegación simulada.

## Comprobación automatizada del preparador y del instalador

Desde el repositorio del harness: `python -B tests/test_vscode_pilot.py -v`. Comprueba preview sin escrituras, la fixture aislada histórica de 25 archivos (solo para pruebas del preparador), las fixtures globales de cinco archivos y cuatro archivos (sin `AGENTS.md`), negativa a sobrescribir, destino sin padre y fallo esperado. La misma suite prueba instalación/retirada en un HOME temporal, preservación de config y colisiones. La CI comprueba también el catálogo y empaquetado; no invoca Codex ni prueba su interfaz.

La evidencia vigente del preparador y CI se mantiene en [calidad](context-evaluations.md). Esta guía no acumula resultados por ejecución.

## Piloto comparado CLI y VS Code (histórico)
Usar destinos nuevos separados, mismos inputs y revisión del harness; no repetir la prueba sobre funciones ya implementadas ni compartir escritores. Registrar preflight de [instalación](installing.md). CLI interactiva y VS Code: comprobar descubrimiento de los trece perfiles y las 49 skills globales, y activación de los nueve procedimientos esenciales del piloto, modelo/effort si observables, permisos y origen único; ejecutar el mismo encargo y comprobar diff/test. Usar el flujo Goal y continuidad descrito arriba en cada cliente si está expuesto; no afirmar persistencia de efectos por chat recuperado. Git worktree opcional: comprobar aislamiento de archivos y no compartir recursos mutables externos. Desktop no es un criterio de aceptación. CLI exec/review opcionales con presupuesto/autorización; no son sustitutos de tests. Capacidades ausentes: BLOCKED/N/A justificado según criterio; no transferir resultados entre superficies. Registrar solo evidencia material en calidad/estado existente.


## V1-E — Aceptación consolidada de 1.0.0-rc.1
Una instalación/actualización controlada desde distribución D7 aprobada; registrar revisión, checksum, status y Doctor. Preservar modelo/esfuerzo, permisos, config ajena, datos y proveedores. Verificar origen único de 13 perfiles/49 skills, cuatro hilos simultáneos realmente observados más coordinación, selección de skills con prueba positiva y Kronos SEO/GEO sobre fixture. Context MCP: cinco modos, límites y recuperación exacta; Learning: consulta, borradores opt-in y ausencia de aprobación MCP; ensayo v1→v4 en copia antes de migración real autorizada. Hook: comprobar declaración/shell Windows/confianza nativa, evento sintético y luego captura autorizada; no inventar atribución o tokens ausentes. Panel: grafo, filtros, refresco, revisión de propuesta/commit, cierre/expiración; Doctor, respaldos y recuperación. Comparar 2 vs 4 hilos y baseline comparable RC2/RC4 según disponibilidad con mismo modelo/esfuerzo y tareas equivalentes, incluyendo coste de herramientas/contexto, calidad y retrabajo; no inferir cuotas. Cada criterio PASS/FAIL/BLOCKED/NOT_RUN con evidencia local depurada. No publicar estable hasta resolver gates críticos; excepciones no críticas solo explícitas. No instalar herramientas o agentes adicionales para superar un criterio sin brecha demostrada.


## V1-E08 — RC5 candidato Mundo Cristal

E06 y E07 principales aceptados localmente en RC4; inventario 49/13, cuatro simultáneos según operador, 90 intentos/85 con uso, integridad SQLite PASS. E08.1 búsqueda Atlas, Context, selección de funciones y modo automático observados; filtro aceptado por operador; cierre rechazado, no certificado. RC5 mantiene grafo y snapshots de solo lectura, navegación seccionada, máximo 12 resultados por página, estado de vista/filtros en sessionStorage del origen local, controles de cierre en todas las secciones y barra diaria limitada. Referrer-Policy same-origin permite que el navegador envíe Origin en el POST local sin referrer a terceros; se mantienen token de ruta, Host, Origin exacto, límites, CSP y expiración. Pruebas de navegador real: abrir, filtrar, paginar, seleccionar relación con teclado, refrescar y conservar vista, verificar ancho móvil y movimiento reducido, cerrar con confirmación y rechazo posterior. No aprobar propuestas desde vista estructural; revisión separada y expiración pendientes. No añadir dependencias ni cambiar addons, modelos, agentes o datos. CI y aceptación RC5 pendientes.
