# Prisma Migration & Data Recovery Intelligence
Versión 0.1.0 | 2026-12-09

## Identidad y precondiciones
Fijar versión origen/destino, motor, herramienta e historial, drift, esquema, consumidores, volumen/espacio, bloqueos y objetivo de recuperación autorizado. No editar migración ya aplicada sin procedimiento explícito; preferir evolución versionada. Distinguir transformación compatible, irreversible y destructiva. Diseño, ensayo, ejecución y aceptación son estados diferentes. No operar producción, borrar, restaurar ni copiar datos reales sin autorización específica.

## Selección de transición
Cambio pequeño compatible: evolución directa si consumidores lo toleran. Coexistencia: expandir, migrar/validar, cortar y contraer con barreras; solo cuando necesaria. Backfill grande: lotes por clave estable, versión de transformación, checkpoint ligado al commit o replay seguro, límite y condición de parada. Evitar sobreescribir escritura nueva con lectura antigua: versión esperada, captura/corte o conciliación. Importación: staging, identidad, formato, unidad, precisión, mapeo, procedencia, deduplicación y rechazos auditables. No rellenar, truncar ni descartar silenciosamente. No asumir DDL transaccional, online o doble escritura consistente.

## Barreras de corte
Preflight: destino e identidad de plan comprobados, permisos, respaldo consistente, capacidad y compatibilidad. Exclusión de ejecutores según mecanismo real; si una migración previa puede seguir activa, no relanzar. Verificar equivalencia por clave, subconjuntos, relaciones, totales, unidades, nulos, restricciones y consumidores. Conteos iguales no prueban equivalencia. Probar interrupción/reanudación y repetición segura. Antes de retirar formato antiguo, comprobar backfill completo, adaptación o retiro de consumidores y autorización del paso destructivo. Diferenciar rollback de transacción, rollback de versión, restauración, forward-fix y compensación; script down no recupera datos eliminados.

## Respaldo y restauración
Usar mecanismo consistente soportado, incluyendo journal/WAL y dependencias necesarias según motor. Identificar punto y cadena recuperable, integridad, versión, protección de información, destino y ventana. Ensayar restauración solo en destino aislado, sin activar consumidores, envíos ni tareas externas. Verificar estructura, restricciones, identidad, totales, relaciones y uso funcional. No sobrescribir origen para probar. Un checksum correcto no acredita significado.
Antes de volver a servir, reconciliar escrituras posteriores, operaciones inciertas, deduplicación, colas, cursores y réplicas. Revalidar permisos/revocaciones, bajas y retenciones posteriores contra autoridad autorizada distinta de la copia antigua. Mantener salida y consumidores aislados si falta garantía; no restaurar acceso revocado. Definir barrera de retorno, criterio de parada y alternativa. Medir pérdida y tiempo extremo a extremo solo en prueba representativa; RPO/RTO son objetivos acordados, no promesas.

## Evidencia
Fixtures sintéticos: incompatibilidad de versión, copia incompleta, caída antes/después de checkpoint, reejecución, datos rechazados, concurrencia de backfill, respaldo antiguo con revocación posterior, operación incierta y réplica atrasada. Comprobar conservación del origen y efectos. Registrar plan, versión, ejecución, equivalencia, rechazos, recuperación y limitaciones. PROPUESTO, IMPLEMENTADO_NO_EJECUTADO y resultado observado no son intercambiables.
