# Línea base de calidad — Codex
Versión 0.1.0 | 2026-12-09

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
