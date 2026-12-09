# Architecture Intelligence — Atlas

Versión 0.1.0 | 2026-12-09

Seleccionar solo la sección que resuelve la decisión. No exige DDD, microservicios, ADR ni PoC para cambios ordinarios.

## Estructura
Separar cuatro ejes: organización lógica (módulos/capas), dirección de dependencias, topología de ejecución y autoridad/consistencia de datos. Comparar preservar, reorganizar o separar procesos. Un monolito modular puede usar puertos y adaptadores; distribución requiere aislamiento o despliegue independiente demostrable y asume red, consistencia y operación. Dibujar un recorrido crítico de entrada a efecto confirmado. Definir responsabilidad, interfaz, dependencias permitidas, propietario de datos e invariante por módulo. Contrastar dependencias reales; carpetas no prueban desacoplamiento.

## Dominio
Usar vocabulario y reglas confirmados; una incógnita no se transforma en requisito. Delimitar contextos por significado, reglas y evolución, no por cantidad de servicios. Entidad = identidad y ciclo de vida; objeto de valor = igualdad por valor; agregado = frontera de invariantes; servicio de aplicación = coordinación. No introducir clases sin necesidad. Modelar comando, actor, precondición, efecto, destino y rechazo; separar estado de negocio, transporte y vista. Contrastar identidad duplicada, concurrencia, transiciones inválidas y unidades. Nexo concreta operaciones y Prisma prueba garantías persistentes.

## Tecnología
Filtrar por OS, hardware, runtime, conectividad, compatibilidad, licencias, seguridad y presupuesto. Comparar conservar, ampliar o sustituir con coste de build, distribución, actualización, migración, mantenimiento y salida. Tauri/Electron/nativo no se eligen por reputación; comprobar WebView, IPC, target y periféricos. SQLite u otro motor según autoridad, concurrencia y recuperación. Documentación, build y runtime son evidencias diferentes. Registrar fuente/versiones y prueba discriminante; no inventar benchmarks ni instalar para explorar sin autorización.

## Evolución
Diferenciar defecto, deuda con impacto, obsolescencia y gusto. Comparar reparación, refactor incremental, adaptador, modernización o reconstrucción. Caracterizar comportamiento, formatos y consumidores reales. Si versiones coexisten, fijar matriz de compatibilidad y autoridad por fase. Expandir antes de contraer solo si necesario; retirar cuando consumidores ya no dependan. Un flag temporal tiene dueño y condición de retiro. Evitar doble escritura sin garantía. Distinguir reversión de código, recuperación de datos y compensación de efectos. Un respaldo no prueba restauración.

## Resiliencia
Definir funciones esenciales, dominios de fallo, dependencias, invariantes y estado seguro. RTO/RPO solo como requisitos aprobados o propuestas. Para corte eléctrico: commit durable y recuperación de pendientes. Para red perdida: operación local autorizada, sin confirmación remota ficticia. Para saturación: admisión limitada y rechazo explícito. Para corrupción: restauración comprobada. Para actualización: coexistencia y recuperación. Distinguir disponibilidad, integridad, durabilidad y recuperabilidad. Evitar reintentos en cascada, colas ilimitadas y split-brain. Probar escenarios en entorno autorizado, nunca provocar fallos destructivos en producción. En OT no modificar interlocks ni autoridad física.

## Gobierno y entrega
Decisión material: referencia, estado, requisito/invariante, alternativas, decisión, argumento en contra, consecuencias, evidencia, riesgo, condición de reconsideración y transición. Usar registro existente. Si contrato cambia, señalar consumidores y evidencia invalidada. Contrastar diseño con dependencias y autoridad reales, no con nombres. Excepción autorizada no elimina garantías obligatorias. Codex integra y acepta; Atlas puede implementar lo asignado y la comprobación separada procede cuando sea necesaria.
