# Migración NexoHarness Codex — VS Code
Versión 0.17.0 | 2026-12-09

## Estado y decisión
Superficies objetivo: extensión oficial Codex en VS Code Stable y Codex CLI, Windows local; GPT-6 Luna si está disponible. Decisión explícita del usuario: Desktop fuera del alcance y no bloquea entrega. Instalación global de usuario compartida, no por proyecto. Motor y agentes nativos, sin orquestador externo ni API de pago obligatoria. Codex principal dirige, implementa, asigna recursos exclusivos e integra; los nueve especialistas pueden escribir y probar dentro de permisos efectivos, los tres perfiles genéricos sirven de alternativa. Configuración inicial: límite de dos subagentes según configuración existente; comprobar comportamiento real en IDE. No simular delegación ni ampliar permisos. Fuente de referencia: Kilo-Global-Harness, sin copiar su runtime. Evidencia CLI/desktop histórica no certifica IDE.

Base instalable 0.11.0; candidato experimental 0.12.0 (C09.2): 49 skills (45 migradas y 4 adicionales), 24 referencias especializadas, 12 perfiles. [Catálogo](../catalog/components.json) y [evaluación](skills-migration.md). Nueva política transversal: hasta diez documentos canónicos activos, estado vigente e historial mínimo; pruebas focalizadas durante implementación, integración y consolidación en suites existentes, registro único de calidad vigente. Aplicada al propio repositorio mediante diez fuentes activas y redirecciones breves para rutas anteriores; eliminación física pendiente de verificar consumidores.

## Roadmap vivo
| Fase | Entrega | Estado |
|---|---|---|
| C01–C04 | Arquitectura, equipo, skills comunes, continuidad y piloto | Implementado; checks previos PASS; runtime pendiente |
| C07.1–C07.5 | Especialización de nueve agentes y política documental/calidad | Preparada; equivalencia y evaluación funcional pendientes |
| C07.6 | Conciliación transversal y consolidación documental propia | Implementado: diez fuentes activas, 25 skills transversales conciliadas; nueva CI y runtime pendientes |
| C08 | Native First, descubrimiento y consumo | C08.1 PASS; C08.2 Goal, coordinación y recuperación nativas preparadas, CI de procedimientos PASS; runtime pendiente. C08.3 evaluación y resumidor JSONL PASS; sin hooks por defecto; uso real pendiente |
| C09 | Optimización lingüística: STE interno, salidas en español | C09.1 PASS (48300676159); C09.2 doce perfiles, seis skills comunes y AGENTS global adaptados; CI propia/runtime pendientes. C09.3: especializadas |
| C05 | Piloto CLI y VS Code: modelo, delegación, escritura, pruebas, continuidad | NOT_RUN; [protocolo](vscode-pilot.md) |
| C06 | Instalación global de usuario, retiro y actualización recuperable | Instalador y recuperación PASS; C06.3 paquete global 0.11.0 y lanzador publicados en rama, CI de distribución PASS (48296407162); runtime pendiente |

## Evidencia vigente
- Evidencia vigente centralizada en [calidad](context-evaluations.md). CI de recuperación C06.2, optimización C08.1 y C08.2 completa (5f849a7) PASS; C08.3 (0d3bd35) PASS; distribución 0.11.0 PASS; C09.1 PASS; C09.2 requiere CI propia. El piloto aún no se ejecutó en VS Code; modelo y delegación no certificados.
- Base instalable en work/vscode-coordinated-team, PR #1; C09 en research/c09-language-benchmark, aislada. MAIN sin fusionar. No publicar como release certificado; instalación global de usuario es la decisión autorizada, ejecución real en equipo aún pendiente.

## Próxima acción
Continuar C09 por bloques, medir y revisar fidelidad antes de promover. Mantener artefacto 0.11.0 intacto. Instalar núcleo global 0.11.0 y ejecutar C05 con catálogo, delegación, Goal y continuidad en ambos clientes. MCP, plugins externos y add-ons quedan para fase posterior, tras validar el núcleo. No introducir hooks ni OTel sin carencia reproducible; si el piloto demuestra una, evaluar el mínimo mecanismo nativo. Ejecutar piloto C05 en IDE y CLI antes de certificar o fusionar; usar capacidades nativas antes de añadir infraestructura. Retirar redirecciones solo tras comprobar consumidores. No crear nuevos informes por fase; actualizar este estado y registro de cambios mínimo. Fuentes técnicas y versiones viven en catálogo y referencias; Git conserva historial detallado.

## Cambios materiales recientes
- C09.2 — 2026-12-09: nueve especialistas y tres auxiliares optimizados; contrato TOML y límites de roles verificados por pruebas estructurales propuestas. CI propia pendiente.
- C09.1 — 2026-12-09: política STE/Spanish, seis skills comunes, Nexo/Veritas y plantilla global; candidato 0.12.0, sin cambio a distribución 0.11.0.
- C06.3 — 2026-12-09: primera distribución global Windows 0.11.0, lanzador CMD y comprobación del ZIP extraído; sin add-ons. CI de distribución y piloto real pendientes.
- C08.3 — 2026-12-09: hooks/OTel no activados; resumen local y acotado de eventos JSONL explícitos, pruebas de privacidad y límites; sin nuevo servicio ni instalación adicional. CI y runtime pendientes.
- C08.2 — 2026-12-09: candidato 0.11.0, Goal/continuidad nativa, cuatro procedimientos y escenarios; piloto ampliado, actualización de AGENTS.md propio sin drift. CI de procedimientos PASS; runtime pendiente.
- C08.1 — 2026-12-09: candidato 0.10.0, 13 descripciones compactadas, plantilla global y diagnóstico opcional de archivos globales; no cambiar presupuesto ni modelos. CI de descripciones PASS.
Historial detallado en Git, incluyendo especialización Atlas/Lumen 0.4.0 y base anterior.
