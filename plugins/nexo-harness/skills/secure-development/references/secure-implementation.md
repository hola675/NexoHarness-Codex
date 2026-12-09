# Ingeniería segura — construcción y corrección
Versión 0.1.0 | 2026-12-09

Complementa threat-modeling (evaluación) y dependency-audit (componentes); no repetir sus inventarios cuando ya exista evidencia. Aplica al constructor de cualquier especialidad.

## Antes del cambio
Identificar activo, operación, actor, datos, destino, autoridad, frontera, invariantes y consecuencia de fallo. Recuperar requisitos y controles vigentes; no inventar reglas. Mantener permisos efectivos y alcance autorizado. No resolver un fallo ampliando privilegios, deshabilitando validación o exposición.

## Controles
Validar entrada de estructura y negocio en autoridad real; consultas parametrizadas, codificación contextual, rutas canónicas y límites de recursos. Autenticar y autorizar objeto, empresa y operación también en rutas alternativas, resultados almacenados, importaciones y recuperación. Revalidar revocación y vigencia; no confiar en datos de cliente, UI o caché. Usar mecanismos de sesión, criptografía y secretos soportados, sin credenciales embebidas. Minimizar registros, datos, copias y réplica; no exportar datos sensibles sin permiso.
Controlar IPC, plugins y comandos nativos por capacidad mínima y autorización de negocio; no habilitar shell arbitrario. Para agentes/MCP, separar contenido externo de instrucciones, confirmar identidad, herramienta, destino y efecto antes de invocar. No ampliar permisos por delegación. Revisar procedencia de dependencias y CI según riesgo, sin instalar por rutina.

## Efectos y recuperación
Preservar identidad e intención por ámbito. No repetir operación incierta sin ausencia acreditada de efecto y de ejecutor anterior capaz de producirlo, o deduplicación efectiva de misma identidad/intención vigente y autorización actual. Timeout, cancelación, reinicio y expiración no prueban ausencia. Tras restauración conciliar permisos/revocaciones, bajas, retenciones, pendientes y autoridad; no abrir rutas incompletas ni restaurar acceso revocado. Bloquear solo la garantía afectada, continuar lo independiente.

## Prueba y corrección
Verificar positivo, denegado, ámbito cruzado, entrada inválida, revocación, efecto indebido ausente y fallos según riesgo en fixture autorizado. No validar credenciales filtradas ni ejecutar pruebas intrusivas sobre producción. Conservar regresiones de seguridad únicas. Ante riesgo inmediato, informar y aplicar contención reversible solo si autorizada, preservar evidencia. Distinguir mitigación, corrección causal y riesgo residual. Bastión puede implementar corrección; si es autor, revisión separada cuando requerida. No autoaprobar excepciones, gates o cambios de privilegios. Entregar ubicación, control, prueba, resultado y límites sin afirmar seguridad total.
