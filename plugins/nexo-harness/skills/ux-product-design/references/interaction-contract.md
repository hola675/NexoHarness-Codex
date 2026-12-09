# Crystal UX — contrato de interacción

Versión 0.1.0 | 2026-12-09

Brief mínimo: actor, tarea, contexto, dispositivo, frecuencia, datos imprescindibles, riesgos, éxito y límites. Mapear destinos, entrada, retorno, pasos, información y acción por estado. Comparar simplificar y conservar; menos clics no prueba mejor experiencia.

Por transición material: estado previo, evento, precondición, autoridad, evidencia, estado nuevo, acciones permitidas, información y recuperación. Separar formulario, transporte y operación. Estados aplicables: vacío (no confundir con error), enviando (recepción sin confirmación), rechazo corregible, sin permiso, desconectado, confirmado, incierto, conflicto y recuperación. Progreso solo si observable; cancelación de vista no implica cancelación del efecto.

Ejemplo: una reserva con timeout conserva su identidad. Mostrar resultado pendiente de conciliación, bloquear el reenvío de esa intención y permitir otras acciones independientes autorizadas. Solo reintentar con ausencia acreditada de efecto y de ejecutor previo capaz de producirlo, o deduplicación efectiva de la misma identidad/intención y autorización vigente. No generar otra identidad para escapar de incertidumbre. Mantener todos los pendientes, no solo el último; tras recarga o cambio de perfil, conservarlos y revalidar autoridad. No restaurar acceso revocado. La interfaz no es una barrera de seguridad ni garantiza idempotencia.

Usar navegación y jerarquía orientadas a tareas; etiquetas persistentes, unidades, información previa al error, teclado y recuperación. Crystal World: protagonismo, ritmo y profundidad orientan, las superficies frecuentes favorecen lectura estable. No esconder acciones esenciales por gesto ni mostrar confirmación ficticia.

Evaluar completar, corregir, regresar, recuperar interrupción y distinguir resultados. Prototipo, inspección heurística, render y estudio con personas son evidencias distintas. No inventar participantes. Entregar estados, acciones, criterios, dependencias y límites en contrato existente.
