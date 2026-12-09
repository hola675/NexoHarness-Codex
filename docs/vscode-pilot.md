# Piloto C05 — Codex local en Windows
Versión 0.4.0 | 2026-12-09

## Preparación
Requiere Python 3.11+ y una carpeta padre existente, fuera del repositorio del harness. No requiere red, API, marketplace ni instalación global. Desde el checkout de la rama:

```powershell
python .\tools\prepare-vscode-pilot.py --target D:\Proyectos\NexoPilot-C05 --preview
python .\tools\prepare-vscode-pilot.py --target D:\Proyectos\NexoPilot-C05
cd D:\Proyectos\NexoPilot-C05
git init
python -B -m unittest -v
code .
```

La primera prueba debe fallar por NotImplementedError de las dos funciones pendientes. Un error de importación o de entorno no es la referencia prevista. No modificar test_acceptance.py. El preparador incluye nueve especialistas y nueve skills propias (excluye el evaluador de repositorios de terceros y tres perfiles auxiliares, innecesarios para el piloto). Las copias quedan dentro del proyecto; si ya está instalado el plugin global, comprobar origen de skills para evitar duplicidades. No usa ni modifica la configuración global. La ejecución del preparador no prueba descubrimiento ni delegación. Si una copia se interrumpe, conservar el directorio parcial y utilizar otro destino nuevo tras inspeccionarlo.

## En Codex IDE
Abrir carpeta de prueba, confirmar confianza y sesión nueva. Registrar versión VS Code/extensión, modelo ofrecido (preferencia GPT-6 Luna), y permisos normales. Comprobar /skills o selector $ y agentes realmente disponibles.

Encargo para pegar en Codex:

> Aplica NexoHarness. Implementa subtotal_cents en price.py y remaining_stock en stock.py mediante dos especialistas nativos distintos (Nexo y Prisma), asignando un archivo exclusivo a cada uno. Ambos aceptan únicamente enteros no negativos (bool no válido); stock solicitado no puede superar el disponible. Devuelve ValueError para entradas inválidas. No modifiques test_acceptance.py. Durante cada implementación ejecuta la clase de pruebas afectada (PriceTests o StockTests). Integra y ejecuta python -B -m unittest -v, revisa el resultado con Veritas y corrige si es necesario. Aplica canonical-project-documentation y actualiza docs/PROJECT-STATE.md con evidencia vigente (no crear un certificado separado) y deja una segunda tarea pendiente: documentar ejemplos válidos e inválidos en README.md, sin cambiar funciones. Detente al finalizar la primera fase para probar reapertura.

Abrir una nueva sesión de Codex en la misma carpeta. Pedir: «Continúa el proyecto desde el estado real y completa la tarea pendiente». Comprobar que solo añade documentación y que no reimplementa funciones ya verificadas.

## Criterios de evidencia del piloto (NOT_RUN hasta ejecución real)
| Criterio | Resultado inicial |
|---|---|
| Preparador: rutas y contenido copiados | NOT_RUN |
| Pruebas iniciales fallan por la causa esperada | NOT_RUN |
| GPT-6 Luna seleccionado y modelo efectivo de los hijos si observable | NOT_RUN |
| Perfiles y skills locales descubiertos | NOT_RUN |
| Dos delegaciones reales, con archivos exclusivos | NOT_RUN |
| Cuatro casos de unittest y subcasos pasan sin modificar los tests | NOT_RUN |
| Revisión y reapertura completadas sin trabajo duplicado | NOT_RUN |

Registrar comandos, diff, versión y observación nativa, sin incluir historial privado. No inferir simultaneidad solo por la existencia de dos hilos. Si un perfil o skill no aparece, marcar BLOCKED en el criterio afectado y anotar qué se observó. El coordinador puede resolver otras partes sin afirmar delegación simulada.

## Comprobación automatizada del preparador

Desde el repositorio del harness: `python -B tests/test_vscode_pilot.py -v`. Comprueba preview sin escrituras, 25 archivos copiados fielmente, negativa a sobrescribir, destino sin padre y fallo esperado de la fixture. La CI comprueba también el catálogo y empaquetado; no invoca Codex ni prueba su interfaz.

La evidencia vigente del preparador y CI se mantiene en [calidad](context-evaluations.md). Esta guía no acumula resultados por ejecución.

## Piloto comparado CLI y VS Code
Usar destinos nuevos separados, mismos inputs y revisión del harness; no repetir la prueba sobre funciones ya implementadas ni compartir escritores. Registrar preflight de [instalación](installing.md). CLI interactiva y VS Code: comprobar descubrimiento de nueve roles y nueve skills, modelo/effort si observables, permisos y origen único; ejecutar el mismo encargo y comprobar diff/test. Usar mecanismos nativos de reapertura, /compact y Goal en un objetivo posterior acotado si están expuestos; no afirmar persistencia de efectos por chat recuperado. Git worktree opcional: comprobar aislamiento de archivos y no compartir recursos mutables externos. Desktop no es un criterio de aceptación. CLI exec/review opcionales con presupuesto/autorización; no son sustitutos de tests. Capacidades ausentes: BLOCKED/N/A justificado según criterio; no transferir resultados entre superficies. Registrar solo evidencia material en calidad/estado existente.
