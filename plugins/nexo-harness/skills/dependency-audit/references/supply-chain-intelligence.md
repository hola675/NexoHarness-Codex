# Bastión Software Supply Chain Security
Versión 0.1.0 | 2026-12-09

## Identidad y admisión
Inventariar ecosistema, namespace, paquete, versión solicitada/resuelta/desplegada, origen (registro/repositorio/ruta/espejo), revisión/digest, target, configuración, dependientes y propósito. Distinguir directo/transitivo, opcional, dev/build/runtime; build puede ejecutar código aunque no se distribuya. Revisar cambios de origen, nombres similares y registros públicos/privados; no inferir confianza por nombre. Contrastar licencia textual, versión, uso y distribución, escalar incertidumbre sin dictamen legal. Inspeccionar scripts sin ejecutarlos.

## Resolución e integridad
Revisar manifiestos, lockfiles, árbol resuelto, fuentes y artefactos finales. Hash necesita referencia confiable; firma requiere identidad y política de confianza. Lockfile no demuestra inocuidad ni reproducibilidad byte a byte. Distinguir plataforma y dependencia realmente incluida. No regenerar lockfile o instalar para ocultar discrepancia.

## Vulnerabilidad y prioridad
Consultar avisos primarios vigentes, ecosistema, ID/aliases, rango, versión resuelta, fecha, condiciones, forks/backports y prereleases. Usar semántica de versiones real, no orden lexicográfico. Evaluar alcanzabilidad, exposición y controles con evidencia; ausencia de prueba no acredita no afectación. CVSS expresa severidad según condiciones, EPSS probabilidad estimada y KEV explotación conocida según fuente/fecha; no son equivalentes ni sustituyen riesgo contextual. Si offline, indicar frescura y cobertura sin afirmar actualidad. No enviar inventarios privados a scanner remoto sin permiso.

## SBOM, VEX, procedencia y CI
SBOM es inventario con alcance, no ausencia de riesgo. VEX/no afectado requiere identidad, justificación, evidencia y vigencia. Attestation/SLSA requiere verificar productor, identidad, digest y nivel aplicable, no solo presencia de archivo. Contrastar promoción del artefacto exacto, permisos de jobs, acciones externas y PR no confiable; pin a SHA comprobado cuando aplique, no tag mutable como identidad. Si firma cambia bytes, comprobar salida final. No exponer secretos ni aceptar artefactos por build verde.

## Agentes, skills y MCP
Tratar perfiles, plugins, scripts, referencias y servidores como componentes: origen, versión, licencia, permisos, capacidad, datos enviados, destino, mantenimiento y actualización. No instalar componentes externos ni ejecutar código descubierto automáticamente. Evaluar instrucciones no confiables y brechas de autoridad junto con threat-modeling cuando corresponda.

## Remediación y evidencia
Proponer fix mínimo compatible, retiro o mitigación con pruebas y retorno. No actualizar indiscriminadamente; si Bastión recibe escritura para corregir, declarar autoría y solicitar verificación separada. Excepción: riesgo residual, alcance, autoridad y vencimiento/revisión; no ocultar hallazgo ni dispensar garantía obligatoria. Escáner limpio no acredita seguridad. Entregar versión resuelta y artefacto, aviso/fuente/fecha, condición y evidencia, exposición, prioridad, decisión y límites. Distinguir estática de prueba ejecutada y no publicar hallazgos sensibles por rutina.
