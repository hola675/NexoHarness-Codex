# Línea base de calidad — Codex
Versión 0.2.0 | 2026-12-09

## Adopción
En primer trabajo material, identificar raíz, instrucciones, runners, scripts, fixtures, CI, pruebas manuales y puertas obligatorias. Reutilizar roadmap/registro de calidad existente; no imponer un archivo, marcador Kilo, servicio, runner ni tag. Si no existe sistema, establecer comprobaciones mínimas y pendientes reales. Una nota inicial no prueba auditoría concluida. Codex principal o escritor asignado mantiene estado; Veritas verifica según rol.

## Contenido proporcional
Registrar ámbito, revisión/inputs, garantías y oráculos, pruebas y resultados observados, dependencia material, riesgos, pendientes, dueño y siguiente paso. Usar estados de evidencia explícitos; distinguir sistema reconocido/parcial/bloqueado de validación de cambio y aceptación de release. No declarar completo por mero archivo. Evitar secretos y datos de clientes.

## Vigencia
Al retomar, comprobar identidad del proyecto, revisión, configuración, dependencias, entorno y criterios pertinentes. Reutilizar evidencia válida, no repetir por turno/agente. Un fork/worktree divergente no hereda automáticamente resultados. Cambio local invalida comprobaciones afectadas; cambios de runner, CI o contrato común exigen revisar alcance dependiente. No imponer caducidad arbitraria ni reescribir todo por versión. Si falta evidencia, preservar lo válido y seleccionar pendientes.

## Optimizar sin pérdida
Antes de retirar tests, mapear garantía, oráculo, frontera, negativos, regresiones únicas, plataformas y sensibilidad. Dos tests con distinto nivel pueden ser complementarios. Comparar candidato y base con selección, resultado, duración, recursos y estabilidad cuando medibles. No reducir por cuota ni eliminar casos por flakiness; corregir causa. Si equivalencia incierta, conservar ambos. Reducción material requiere comprobación separada de quien la implementó. Aceptar no cambiar si no hay reducción segura.

## Entrega
Registrar comando, casos ejecutados/omitidos, exit/resultado, revisión, entorno, evidencia y límites. No confundir PASS estático con ejecución, ni auditoría de suite con aprobación de release. Actualizar estado solo por cambio material, sin segundo tablero. Si una comprobación obligatoria está bloqueada, continuar partes independientes autorizadas y no promover el resultado como certificado.

## Ciclo de implementación y cierre
- Antes: identificar contrato, delta, dependencias directas, suite y oráculo existente. Seleccionar pruebas focalizadas; cuando viable obtener resultado de referencia, no repetir toda la suite por rutina.
- Durante: modificar producto y pruebas asignadas; ejecutar selección por incremento. Reutilizar casos parametrizados y fixtures; añadir regresión única cuando el defecto lo justifique. Experimentos temporales aislados con dueño, propósito y condición de retiro; no convertirlos en suite permanente por defecto.
- Integración: mapear casos nuevos a garantías existentes; integrar en suite mantenida, eliminar duplicados solo con equivalencia semántica comprobada y revisión separada si material. Conservar negativos, casos límite, compatibilidad, concurrencia, seguridad y recuperación. Ejecutar selección integrada, vecinos y puertas obligatorias. Si no se acredita equivalencia, conservar casos y registrar pendiente.
- Cierre: actualizar QUALITY.md o equivalente con revisión, alcance, casos/selección, comandos, entorno, resultado, evidencia y pendientes. No crear documento de certificación por incremento. CI/logs/artefactos se referencian por identidad; no copiar salidas enteras. No etiquetar NOT_RUN, skip ni evidencia antigua como PASS de candidato. Mantener únicamente cambio histórico material y requisitos de retención.

## Inventario sostenible
Organizar por familias lógicas (unidad, contrato, integración, datos, UI/E2E, seguridad, compatibilidad, recuperación, rendimiento, distribución, solo las necesarias). Objetivo hasta diez grupos canónicos; no crear diez, no limitar cantidad de casos ni forzar archivos grandes. Respetar estructura del stack, descubrimiento y suites por módulo/target. Reutilizar runner, fixtures y utilidades; retirar experimentos propios solo tras incorporar garantías útiles y verificar que no hay consumidor, obligación o pérdida. No borrar evidencia ajena ni resultados requeridos. Medir casos, duración, estabilidad y garantías antes/después cuando comparable; si no hay reducción segura, conservar. Un grupo nuevo requiere brecha real; si superar objetivo es necesario para claridad o cobertura, justificarlo sin debilitar pruebas.
