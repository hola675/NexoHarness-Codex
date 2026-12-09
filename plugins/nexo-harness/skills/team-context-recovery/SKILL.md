---
name: team-context-recovery
description: "Recupera trabajo tras reapertura, compactación o interrupción; reconcilia efectos pendientes."
---

<!-- Versión 0.4.0 | 2026-12-09 -->

# Continuidad verificable

No crees una base de memoria ni dupliques el historial de Codex. En un punto de continuación material, actualiza únicamente el estado/roadmap canónico existente dentro del alcance autorizado; sustituye lo obsoleto y conserva historial mínimo. Referencia el registro vigente de calidad y CI, no copies certificados ni reconstruyas conversaciones. Incluye objetivo, decisiones, restricciones, base/revisión, resultados y evidencias, pendientes con dependencias, última acción confirmada y siguiente acción segura. No registres conversaciones completas, secretos, identificadores privados ni datos de cliente en Git. El contexto operativo privado permanece en el mecanismo local autorizado, si existe. No prometas persistencia sin evidencia.

Al retomar, confirma proyecto, rama y estado real; lee instrucciones vigentes y solo las referencias necesarias. Prefiere recuperar la misma sesión nativa (codex resume o /resume en CLI interactiva; chat existente en IDE). Si existe Goal, inspecciona su estado nativo y objetivo antes de decidir. El documento canónico conserva objetivo y checkpoint, no sustituye al estado nativo ni duplica identificadores privados. No restaures ni limpies el workspace para hacerlo coincidir con una nota. Contrasta los resultados aceptados con el objeto y las pruebas; conserva evidencia válida y revalida el delta. Un resumen no demuestra que una prueba se ejecutó ni que un agente continúa activo.

Reconcilia por separado estado de agente, dueño de escritura y efectos pendientes. No reutilices identificadores de otras sesiones. Si un escritor anterior puede seguir activo, no edites ese recurso sin confirmación de cese o aislamiento. Una operación interrumpida no se repite por falta de respuesta: verifica efecto e identidad conforme al protocolo de coordinación. Conserva todas las operaciones inciertas y sus condiciones de conciliación; no reactivar una cancelación sin autorización nueva.

Tras /compact, recupera solo decisiones, criterios, última acción confirmada y dependencias que falten; si el resumen es suficiente, no releer por rutina. Reapertura en chat nuevo: verifica el estado del anterior o el aislamiento, continúa desde evidencia del proyecto, no declares haber retomado el mismo Goal si no lo observas. No reanudar un Goal pausado/cancelado ni ejecutar una mutación pendiente sin autorización vigente y conciliación. Continúa inmediatamente unidades independientes con entradas válidas cuando el objetivo siga autorizado. Si falta un hecho material, marca el bloqueo localizado; no reabras fases cerradas sin regresión, ni releas todo el repositorio. Reporta solo lo recuperado, lo incierto y la próxima acción.
