# Nexo Backend Intelligence — garantías de operación
Versión 0.1.0 | 2026-12-09

Seleccionar solo las garantías afectadas. No imponer HTTP, ORM, microservicios ni broker. No usar datos de producción para verificar comportamiento.

## Composición y lógica de negocio
Identificar comando o consulta, actor, ámbito, autoridad, consumidores, unidad de consistencia e invariantes. Mantener reglas de dominio en el servicio competente, no dispersarlas por UI y adaptadores. Modelar precondición, transición, efecto y rechazo. Usar precisión exacta para dinero, unidades y reglas temporales aprobadas. Separar hechos y políticas pendientes; no inventar impuestos, redondeos, descuentos o límites.
Una consulta no debe mutar el estado de negocio. Un comando solo confirma cuando se cumple el contrato de autoridad. Preservar el mismo resultado semántico aunque cambie el transporte.

## API Intelligence
Definir contrato de entrada, salida, errores, identificadores, unidades, límites y compatibilidad. Si HTTP, verificar semántica y versión; una aceptación asíncrona no confirma el negocio. Si IPC/Tauri, CLI o llamadas locales, aplicar contrato tipado y autorización equivalente sin fingir HTTP. Validar estructura y negocio por separado; derivar actor y ámbito de contexto de confianza y no de campos aportados por cliente. Comprobar consumidores antiguos y nuevos. No exponer detalles internos, secretos ni existencia de recursos ajenos.

## Transaction Intelligence
Hacer que restricciones, estado y efecto se comprueben dentro de una unidad consistente. Lectura previa, lock de memoria u ORM no garantizan invariantes entre procesos. Seleccionar restricción única, operación condicional, versión esperada, bloqueo o transacción según motor real. Definir concurrencia, rollback, durabilidad y efecto observable; coordinar garantías físicas con Prisma. Para autoridades distintas no asumir atomicidad distribuida; separar pasos y compensación de negocio.

### Identidad y resultado incierto
Identidad semántica estable: ámbito autorizado + clase de operación + identificador idempotente. Comparar intención normalizada (campos, unidades, moneda y defaults significativos). Misma identidad e intención: devolver estado o resultado autorizado sin repetir efecto. Misma identidad con intención distinta: conflicto sin mutación. La versión de transporte no crea un nuevo espacio de deduplicación. Reautorizar incluso si se devuelve un resultado almacenado. Definir duración del registro y no prometer deduplicación después de expirar.
Distinguir recepción, pendiente, confirmado, rechazo definitivo y resultado desconocido. Timeout o cancelación de observación no prueba ausencia de efecto. Mantener todas las identidades inciertas y conciliarlas en la autoridad. Repetir solo con ausencia acreditada de efecto y de ejecutor anterior capaz de producirlo, o deduplicación efectiva de la misma identidad/intención vigente, y autorización actual. Nunca sustituir identidad para evitar conciliación.

## Security Engineering
Autorización de objeto, actor, empresa y operación en la autoridad real, también en consultas de resultado, exportaciones y rutas alternativas. Usar controles existentes, consultas parametrizadas, validación de entradas, límites y manejo seguro de errores. No confiar en claims sin validación ni en filtros de UI. No crear criptografía propia. Evitar datos privados en logs, fixtures o correlaciones. Probar acceso permitido, denegado, cruzado y revocado.

## Performance, Async y Reliability
Medir latencia y recursos con escenario representativo antes de cambiar consultas, índices, caché o concurrencia. Paginación y orden estables cuando contractuales. Caché derivada no equivale a autoridad. Para trabajo diferido, definir admisión, identidad, estado durable, reclamación/reclamación vencida, recuperación, límites, cancelación y resultado terminal. Un worker anterior puede seguir activo; no reasignar efectos sin protección efectiva. No prometer exactly-once. Evitar retries multiplicativos; acotar backoff, timeout y recursos. Dependencia opcional caída: resultado degradado explícito. Arranque requiere readiness efectiva; health 200 no acredita integridad. Tras parada abrupta recuperar pendientes antes de emitir efectos nuevos.

## Oráculos y entrega
Casos según riesgo: rechazo sin mutación; misma clave concurrente; misma clave con contenido diferente; pérdida de respuesta tras commit; dos operaciones inciertas; revocación antes de recuperar resultado; error de dependencia; reinicio y recuperación; saturación. Verificar efecto en autoridad, no solo código de respuesta. Registrar contrato, versión, entorno, evidencia, cambios y criterios NOT_RUN. Si el mismo especialista revisa y corrige, comprobación separada.
