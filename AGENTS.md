# NexoHarness Codex — instrucciones del repositorio

## Alcance

- Este producto apunta exclusivamente a OpenAI Codex.
- Usa el NexoHarness anterior como evidencia y material de evaluación, no como árbol de origen ni dependencia de ejecución.
- Revisa y migra componentes uno por uno. No copies un catálogo completo ni dupliques una capacidad ya presente en el entorno Codex.
- Mantén los componentes seleccionados y sus archivos de soporte dentro de este repositorio como fuente, con instalación global de usuario explícita para CLI y VS Code. No copiar catálogo por proyecto. No dependas de symlinks ni de rutas personales externas.
- Las credenciales nunca se copian, registran ni incluyen en paquetes. Los MCP remotos o servicios con cuenta se declaran opcionales.

## Reglas de trabajo

- Mantén clara la separación entre reglas, skills, roles de agente, flujos, herramientas/MCP, adaptadores, evaluaciones y estado runtime.
- Registra para cada componente de terceros su origen, versión o commit, licencia, modificaciones, dependencias y destino local.
- No ejecutes instaladores de una fuente nueva para inspeccionarla.
- Prefiere capacidades locales, gratuitas y de menor privilegio; verifica disponibilidad, licencia, permisos y coste del servicio antes de integrarlas.
- Optimiza contexto mediante carga bajo demanda, herramientas acotadas y salidas pequeñas; mide fidelidad además del ahorro de tokens.
- Los subagentes solo reciben tareas acotadas e independientes; quien coordina integra y verifica.
- Investigación transversal: antes de construir o evolucionar un sistema, identifica la brecha, estudia fuentes primarias y alternativas pertinentes (algoritmos, arquitectura, datos, código, procesos, seguridad, herramientas e infraestructura), busca contraevidencia, fija procedencia/licencia y decide conservar, adaptar o crear una solución propia. Profundiza cuando el impacto o incertidumbre lo justifique; evita ciclos de búsqueda sin valor.
- Minería: usa únicamente datos, métricas, logs, Git y artefactos autorizados, acotados y pertinentes; conserva contexto, identidades y contradicciones, abstrae conocimiento sin transcripciones ni secretos. No escanees credenciales, historiales privados o proyectos ajenos. Distingue indicio, patrón y causa; no autoapruebes cambios ni manipules evaluadores. Usa los mecanismos existentes de investigación y aprendizaje.
- La observación puede proponer cambios y generar evaluaciones. Nunca se autoaprueban cambios canónicos, permisos o reglas de seguridad.
- No declares que algo está instalado, integrado, validado o listo para usar sin evidencia de Codex en la superficie objetivo.

## Política Git — MAIN limpio

- MAIN (o la rama principal autorizada) es la única rama permanente. Antes de implementar, actualiza desde el remoto, inventaría ramas/PR/worktrees y concilia trabajo previo; objetivo en reposo: solo MAIN.
- Crea una rama temporal desde MAIN actualizado por incremento; máximo dos ramas de trabajo activas adicionales, solo si son independientes y tienen dueño. No abras otra si se alcanza el límite; resuelve o integra primero. Las excepciones de un proyecto requieren autorización expresa.
- El coordinador controla refs y PR; los especialistas no crean ramas por defecto. Verifica cambios, pruebas y CI aplicables en la revisión candidata; integra en MAIN inmediatamente cuando estén conformes y autorizados, verifica el resultado remoto y sincroniza el checkout local sin perder trabajo.
- Retira ramas temporales locales y remotas integradas y worktrees propios limpios; poda refs obsoletas. Comprueba integración real (ancestría o equivalencia demostrada tras squash/rebase), PR, consumidores, escritores y trabajo no integrado antes de borrar. No borres ramas ajenas/protegidas, cambios locales ni commits exclusivos; no fuerces. Si hay incertidumbre, conserva y reporta el bloqueo. Usa git-workflow para el procedimiento.
- La autorización del usuario para un ciclo que incluye merge y limpieza cubre las acciones ordinarias de ese ciclo, no publicaciones ajenas ni ampliaciones de permisos. Nunca omitas gates ni protecciones.

## Política local — Single Workspace

- Una sola carpeta canónica por proyecto, normalmente `D:/Proyectos/<nombre>` en Windows; reutilizar el checkout existente autorizado, no clonar por fase, agente, versión o sesión. Identificar proyecto por remoto y raíz Git real, no por nombre de carpeta. No mover una raíz existente ni sustituir proyectos sin autorización.
- Los cuatro subagentes comparten la raíz y reciben recursos exclusivos. No crear copias ni worktrees por defecto. Si una segunda rama requiere aislamiento físico real, usar un worktree temporal externo a D:/Proyectos solo con autorización explícita, ruta exclusiva y plan de retirada; no duplicar instalaciones, índices ni bases.
- Antes de iniciar y al cerrar, conciliar GitHub, raíz local, refs, worktrees, cambios, stashes y escritores. Tras merge, sincronizar MAIN por fast-forward; retirar exclusivamente copias/worktrees propios de trabajo ya integrado, sin datos únicos ni consumidores. Inspeccionar archivos ignorados/no rastreados, configuración local, bases, secretos y artefactos necesarios sin exponer contenido. No borrar una carpeta por nombre, antigüedad o igualdad de HEAD; conservar y reportar cualquier dato único, ruta ambigua o bloqueo. No ejecutar limpieza recursiva general, reset/clean destructivo ni seguir enlaces.
- Resultado en reposo: una raíz local por proyecto, MAIN actualizado y verificado contra origin/main, sin copias de trabajo sobrantes. Backups explícitos y herramientas globales fuera del árbol de proyectos; no tratar como duplicados proyectos distintos, fixtures necesarias ni datos de usuario. Usar git-workflow para conciliación y retirada segura.

## Estado actual

Consultar [mapa canónico](README.md) y [estado/roadmap](docs/vscode-migration.md); las pruebas vigentes viven en docs/context-evaluations.md. No duplicar versiones, inventario o evidencias en estas instrucciones.

## Equipo coordinado en Codex IDE — v0.2.0 (2026-12-11)

- La extensión Codex de VS Code y Codex CLI en Windows son las superficies objetivo. Desktop queda fuera de alcance. Codex principal es el único coordinador; no crear un orquestador externo.
- Para tareas con partes independientes y beneficio claro, delega proactivamente mediante los subagentes nativos: team-atlas, team-lumen, team-nexo, team-prisma, team-forja, team-faro, team-veritas, team-bastion, team-agora y team-kronos. Elige solo los pertinentes; usa los perfiles nexo-scout/reviewer/worker como alternativas si corresponde. No obligues a que intervenga todo el equipo.
- Cada asignación incluye objetivo, archivos o módulo exclusivo, dependencias, criterios de aceptación y retorno. Un escritor por archivo; las tareas que comparten archivos van en secuencia. El principal integra, comprueba los resultados y sigue con el siguiente incremento desbloqueado sin pedir permiso para acciones rutinarias ya autorizadas.
- Los perfiles nuevos heredan los permisos de la sesión; pueden implementar y probar dentro del alcance. La separación de responsabilidades es operativa, no aislamiento técnico. Cuando un revisor corrija el mismo objeto, el coordinador verifica después o delega una revisión distinta.
- Respeta los límites de la sesión, secretos, cambios externos y trabajo ajeno. No ampliar permisos por cuenta propia. Si un agente o modelo no está disponible, informar y usar la alternativa nativa o ejecución directa.
- Para trabajos largos, usar Goal nativo si el usuario lo elige y está disponible. Conservar objetivo, decisiones, evidencia, checkpoint y siguiente paso en estado existente; no duplicar Goal ni guardar conversaciones o secretos. Al reanudar, verificar estado nativo y real; respetar pausa/cancelación y reconciliar escritores y efectos antes de repetir.
- Mantén máximo diez documentos canónicos activos por proyecto; reutiliza fuentes existentes, actualiza estado vigente y conserva solo historial material. Usa canonical-project-documentation para consolidar sin pérdida. Antes y durante cada incremento, selecciona pruebas focalizadas sobre cambios y dependencias; al integrar, incorpora regresiones únicas a la suite existente, consolida equivalentes con evidencia y ejecuta gates obligatorios. Actualiza un registro de calidad vigente (QUALITY.md o equivalente, incluido en los diez); no crees suites ni certificados por fase. Conserva evidencias requeridas y no retires pruebas sin demostrar equivalencia.
- Configuración autorizada: hasta cuatro subagentes abiertos más el principal (`agents.max_concurrent_threads_per_session = 4`), sujeto al límite efectivo del cliente. No confundir hilos con ramas Git: máximo dos ramas temporales. Usa solo los especialistas útiles; no llenar cupos por defecto. Despacha por dependencias listas, no por oleadas rígidas; el principal integra retornos parciales estables y asigna la siguiente unidad cuando el hilo se haya cerrado y el recurso esté liberado.
- Antes de despachar tareas paralelas materiales, verifica dependencias ausentes/cíclicas y huellas de lectura/escritura/efectos, incluidas interfaces, datos de prueba y recursos indirectos; prioriza las unidades que desbloquean la ruta crítica. Un productor por evidencia equivalente y vigente; reutiliza referencias, no resultados obsoletos. Entregas duplicadas o antiguas no liberan cupos/propiedad ni repiten efectos. Revisión independiente proporcional: requisitos/contrato y calidad técnica sobre resultado estable.
- Comparte contratos versionados, entradas mínimas, decisiones, referencias a artefactos y evidencia mediante mensajes nativos coordinados por el principal. No duplicar búsquedas, pruebas o contexto ni crear otro bus, memoria o plan. Si cambia un contrato, notifica a consumidores, confirma recepción e invalida solo resultados afectados. Un escritor por recurso; revisión independiente sobre objeto estable. Conserva modelo, esfuerzo, permisos y presupuesto; no atribuir mejoras de velocidad o tokens sin medición. Ver docs/vscode-migration.md.
