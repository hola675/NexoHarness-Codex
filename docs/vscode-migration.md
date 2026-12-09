# Migración NexoHarness Codex — VS Code
Versión 0.12.0 | 2026-12-09

## Estado y decisión
Superficies objetivo: extensión oficial Codex en VS Code Stable y Codex CLI, Windows local; GPT-6 Luna si está disponible. Decisión explícita del usuario: Desktop fuera del alcance y no bloquea entrega. Instalación global de usuario compartida, no por proyecto. Motor y agentes nativos, sin orquestador externo ni API de pago obligatoria. Codex principal dirige, implementa, asigna recursos exclusivos e integra; los nueve especialistas pueden escribir y probar dentro de permisos efectivos, los tres perfiles genéricos sirven de alternativa. Configuración inicial: límite de dos subagentes según configuración existente; comprobar comportamiento real en IDE. No simular delegación ni ampliar permisos. Fuente de referencia: Kilo-Global-Harness, sin copiar su runtime. Evidencia CLI/desktop histórica no certifica IDE.

Plugin candidato 0.10.0: 49 skills (45 migradas y 4 adicionales), 24 referencias especializadas, 12 perfiles. [Catálogo](../catalog/components.json) y [evaluación](skills-migration.md). Nueva política transversal: hasta diez documentos canónicos activos, estado vigente e historial mínimo; pruebas focalizadas durante implementación, integración y consolidación en suites existentes, registro único de calidad vigente. Aplicada al propio repositorio mediante diez fuentes activas y redirecciones breves para rutas anteriores; eliminación física pendiente de verificar consumidores.

## Roadmap vivo
| Fase | Entrega | Estado |
|---|---|---|
| C01–C04 | Arquitectura, equipo, skills comunes, continuidad y piloto | Implementado; checks previos PASS; runtime pendiente |
| C07.1–C07.5 | Especialización de nueve agentes y política documental/calidad | Preparada; equivalencia y evaluación funcional pendientes |
| C07.6 | Conciliación transversal y consolidación documental propia | Implementado: diez fuentes activas, 25 skills transversales conciliadas; nueva CI y runtime pendientes |
| C08 | Native First, descubrimiento y consumo | C08.1: 49 descripciones revisadas, 13 optimizadas, instrucciones compactas, doctor ampliado; última CI y runtime pendientes. C08.2 continuidad/Goals siguiente |
| C05 | Piloto CLI y VS Code: modelo, delegación, escritura, pruebas, continuidad | NOT_RUN; [protocolo](vscode-pilot.md) |
| C06 | Instalación global de usuario, retiro y actualización recuperable | Instalador, fixture, actualización/reanudación/reversión y casos adicionales PASS; runtime pendiente |

## Evidencia vigente
- Evidencia vigente centralizada en [calidad](context-evaluations.md). CI de recuperación completa C06.2 (f8174ee) y optimización de skills C08.1 (d587462) PASS; doctor ampliado y revisión documental requieren CI propia. El piloto aún no se ejecutó en VS Code; modelo y delegación no certificados.
- Trabajar en work/vscode-coordinated-team, PR #1. MAIN sin fusionar. No publicar como release certificado; instalación global de usuario es la decisión autorizada, ejecución real en equipo aún pendiente.

## Próxima acción
Validar CI del doctor ampliado; C08.2 adaptar Goals, coordinación y continuidad nativas sin automatizaciones redundantes; priorizar prueba real del catálogo global. Ejecutar piloto C05 en IDE y CLI antes de certificar o fusionar; usar capacidades nativas antes de añadir infraestructura. Retirar redirecciones solo tras comprobar consumidores. No crear nuevos informes por fase; actualizar este estado y registro de cambios mínimo. Fuentes técnicas y versiones viven en catálogo y referencias; Git conserva historial detallado.

## Cambios materiales recientes
- C08.1 — 2026-12-09: candidato 0.10.0, 13 descripciones compactadas, plantilla global y diagnóstico opcional de archivos globales; no cambiar presupuesto ni modelos. CI de descripciones PASS.
- C06.2 — 2026-12-09: actualización incremental, journal de delta, reanudación/reversión explícitas; CI de casos de frontera PASS. No atomicidad global ni recuperación física certificadas.
- C06.1 — 2026-12-09: instalación global nativa, manifiesto de propiedad, preview/install/status/remove y fixture sin copias por proyecto. Actualización recuperable implementada después en C06.2.
- C08.1 — 2026-12-09: VS Code y CLI como únicos objetivos de soporte; Desktop pasa a N/A.
- C08 — 2026-12-09: investigación nativa tres clientes, doctor de metadatos y alcance, preflight y criterios; sin habilitar extras ni fijar modelos.
Historial detallado en Git, incluyendo especialización Atlas/Lumen 0.4.0 y base anterior.
