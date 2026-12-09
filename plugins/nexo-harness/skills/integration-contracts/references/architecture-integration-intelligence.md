# Atlas–Nexo Integration Intelligence
Versión 0.1.0 | 2026-12-09

## Selección del canal
Elegir por propósito, autoridad, topología efectiva, conectividad, latencia, seguridad, mantenimiento y recuperación. Llamada directa para módulo local cohesionado; IPC tipado para frontera nativa; API síncrona si comunicación remota justificada; comando diferido cuando existe desacoplamiento temporal; tablas de intercambio si ese es el canal autorizado. Outbox/inbox para escrituras y eventos separados cuando la garantía lo exige; saga/compensación solo ante efectos multi-autoridad. No introducir red, servicio, cola, API alternativa o acceso a tablas privadas por comodidad. En integración industrial preservar autoridad y canales autorizados; no alterar equipos físicos ni interlocks.

## Contrato de frontera
Identificar productor, consumidor, actor, propietario del hecho, iniciador y autoridad de confirmación, versiones y ámbito de confianza. Fijar entradas/salidas, tipos, unidades, precisión, zona temporal, nulos, cardinalidad, permisos, límites, errores y transiciones. Distinguir identidad del mensaje, operación de negocio y correlación; un hecho consumado no es una orden. Definir orden requerido por entidad/flujo o ninguno, no inferir orden global por FIFO. Documentar semántica de entrega y ventana de deduplicación observables.

## Fallos, identidad y conciliación
Separar recepción, persistencia, aceptación, ejecución y confirmación de negocio. ACK, HTTP 2xx o escritura de una orden no garantizan efecto remoto. Outbox atómica local no garantiza efecto remoto ni entrega única; inbox debe proteger el efecto de consumidor mediante unidad consistente o mecanismo equivalente. Una misma operación puede generar mensajes distintos. Misma clave e intención compatible: recuperar resultado autorizado; contenido incompatible: conflicto sin efecto. Mantener cada incertidumbre por identidad incluso al cambiar canal o versión. Ausencia de registro, cursor atrasado, ACK perdido y retención vencida no prueban ausencia. Repetir mutación solo con ausencia acreditada y sin ejecutor anterior capaz de producirla, o deduplicación efectiva de la misma identidad/intención vigente y autorización actual. Si no hay garantía, bloquear únicamente el reenvío afectado y conciliar mediante autoridad. Compensación también puede fallar; no es rollback transaccional.

## Evolución y consumidores
Identificar versiones desplegadas y dependencias; comparar compatibilidad estructural y semántica, incluidos errores y defaults. Adaptadores en fronteras donde modelos difieren. Fijar autoridad de escritura por fase; evitar doble escritura sin garantía. Definir corte, conciliación y criterio de retiro comprobado. No declarar compatible un esquema aditivo sin comprobar consumidores estrictos.

## Evidencia
Contrastar duplicados de mensaje y de intención, clave incompatible, pérdida de respuesta tras efecto, orden alterado, fallos antes/después de persistencia, versión antigua, autorización cruzada y reimportación parcial. Registrar precondición, estímulo, efecto, autoridad, efectos indebidos ausentes, entorno y límite. Simulación industrial aislada no demuestra operación física. Entregar contrato versionado, mapa de estados/errores, recuperación y pruebas pendientes.
