# Prisma Data Intelligence — modelo y garantías del motor
Versión 0.1.0 | 2026-12-09

## Data Architecture
Separar modelo lógico, motor, topología, autoridad y ciclo de vida. Para TPV/escritorio local, evaluar SQLite si cumple concurrencia y recuperación; para multiusuario, evaluar servidor relacional cuando se justifique. Proyecciones analíticas o documentos no sustituyen OLTP ni relaciones por moda. Comparar conservar frente a alternativa viable por carga real, invariantes, hardware, compatibilidad, coste y mantenimiento. No inventar benchmarks ni imponer nube.

## Database Engineering
Verificar motor, versión, driver, configuración efectiva y alcance por conexión. SQLite: comprobar FK por conexión, afinidad o STRICT si soportado, NOT NULL separado de CHECK, unicidad y semántica de nulos. WAL puede separar lectores y escritor, no garantiza múltiples escritores ni filesystem de red seguro ni durabilidad ante corte eléctrico; verificar synchronous, almacenamiento y requisitos. Manejar SQLITE_BUSY con límites y sin repetir efectos inciertos. No copiar solo el archivo principal de una base activa; usar respaldo consistente soportado. PostgreSQL u otros motores: confirmar aislamiento, restricciones, bloqueo, configuración y roles específicos de la versión. No extrapolar garantía de un motor a otro.

## Modeling y Data Integrity
Distinguir entidad, hecho, proyección y auditoría; definir claves, cardinalidades, autoridad, ámbitos, temporalidad, unidades y nulos. Para importes exactos usar representación decimal o unidades enteras apropiadas y contrato de redondeo, no float binario. Normalizar hechos; desnormalizar solo con reconstrucción e invalidación definidas. Traducir invariantes a restricciones efectivas, transacciones u operaciones condicionales. Proteger carreras mediante restricción o mecanismo real, no read-then-write sin protección. Probar rutas alternativas, duplicados, referencias inválidas, concurrencia y rollback. No reparar ni borrar datos por cargar una skill.

## Query Optimization
Fijar consulta, cardinalidad, distribución y semántica (incluido orden y ámbito). Examinar plan y medición representativa antes de crear índice; considerar selectividad, columnas, coste de escritura, espacio y mantenimiento. Comprobar equivalencia de resultados y rendimiento antes/después. No aplicar hints, vacuum, índices masivos o caché sin brecha. Reducir lecturas y datos innecesarios sin alterar autoridad.

## Data Security y multiempresa
Derivar tenant desde contexto autenticado; incorporar ámbito a claves y referencias cuando corresponda, evitar referencias cruzadas y comprobar filtrado y autorización en todas las rutas. Restricción de integridad no sustituye control de acceso. SQLite local no aporta RLS automáticamente; considerar acceso físico, copias, exportación y cifrado mediante mecanismo soportado cuando requerido. Reautorizar acceso, minimizar réplica, proteger secretos y logs. Probar acceso negativo con fixtures de dos empresas.

## Data Governance
Identificar propietario, fuente de verdad, clasificación, finalidad, procedencia, linaje, calidad y política de retención aprobada por conjunto. Separar borrado lógico, físico, backups, réplicas, exportaciones y dispositivos offline; no prometer borrado instantáneo ni inventar plazos legales. Respetar retención/hold. Tras restaurar respaldo antiguo, conciliar permisos, bajas y retención posterior antes de servir datos. Sin dueño o regla, registrar decisión pendiente, no autocorregir. Entregar esquema, garantías por motor, pruebas, propietarios y riesgos; no declarar cumplimiento normativo ni rendimiento sin evidencia.
