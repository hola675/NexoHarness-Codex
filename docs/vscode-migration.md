# Migración NexoHarness Codex — VS Code
Versión 0.42.0 | 2026-12-09

## Estado y decisión
Superficies objetivo: extensión oficial Codex en VS Code Stable y Codex CLI, Windows local; GPT-6 Luna si está disponible. Decisión explícita del usuario: Desktop fuera del alcance y no bloquea entrega. Instalación global de usuario compartida, no por proyecto. Motor y agentes nativos, sin orquestador externo ni API de pago obligatoria. Codex principal dirige, implementa, asigna recursos exclusivos e integra; los nueve especialistas pueden escribir y probar dentro de permisos efectivos, los tres perfiles genéricos sirven de alternativa. Configuración inicial: límite de dos subagentes según configuración existente; comprobar comportamiento real en IDE. No simular delegación ni ampliar permisos. Fuente de referencia: Kilo-Global-Harness, sin copiar su runtime. Evidencia CLI/desktop histórica no certifica IDE.

Base instalable 0.11.0; candidato experimental 0.12.0 (C09.9): 49 skills (45 migradas y 4 adicionales), 24 referencias especializadas, 12 perfiles. [Catálogo](../catalog/components.json) y [evaluación](skills-migration.md). Nueva política transversal: hasta diez documentos canónicos activos, estado vigente e historial mínimo; pruebas focalizadas durante implementación, integración y consolidación en suites existentes, registro único de calidad vigente. Aplicada al propio repositorio mediante diez fuentes activas y redirecciones breves para rutas anteriores; eliminación física pendiente de verificar consumidores.

## Roadmap vivo
| Fase | Entrega | Estado |
|---|---|---|
| C01–C04 | Arquitectura, equipo, skills comunes, continuidad y piloto | Implementado; checks previos PASS; runtime pendiente |
| C07.1–C07.5 | Especialización de nueve agentes y política documental/calidad | Preparada; equivalencia y evaluación funcional pendientes |
| C07.6 | Conciliación transversal y consolidación documental propia | Implementado: diez fuentes activas, 25 skills transversales conciliadas; nueva CI y runtime pendientes |
| C08 | Native First, descubrimiento y consumo | C08.1 PASS; C08.2 Goal, coordinación y recuperación nativas preparadas, CI de procedimientos PASS; runtime pendiente. C08.3 evaluación y resumidor JSONL PASS; sin hooks por defecto; uso real pendiente |
| C09 | Optimización lingüística: STE interno, salidas en español | C09.1 y C09.2 PASS (48301190708); C09.3a Atlas/Lumen PASS (48301816582); C09.3b Nexo/Prisma PASS (48302422912); C09.3c Forja PASS (48303353800); C09.3d Veritas/Bastión PASS (48314417081); C09.3e Faro/Ágora PASS (48315042399); C09.4a PASS (48317007944); C09.4b PASS (48317821066): 49 skills, doce perfiles y AGENTS global. C09.5a PASS (48319133867); C09.5b PASS (48321258002); C09.5c PASS (48325855126); C09.5d PASS (48326818904); C09.5e PASS (48331859406); C09.5f PASS (48334437232); 89 archivos medidos. C09.6a PASS (48339418977): doce perfiles y tres skills. C09.6b.1 Atlas/Lumen PASS (48372274973); C09.6b.2 Nexo/Prisma PASS (48389713453); C09.6b.3 Forja PASS (48393966859); C09.6b.4 Veritas/Bastión PASS (48394578949); C09.6b.5 Faro/Ágora PASS (48395050049); C09.6b.6 flujo/coordinación/contexto PASS (48397031777); C09.6b.7 implementación/requisitos/diagnóstico/Git/herramientas: cinco skills y casos reforzados (38/49 skills revisadas operativamente); CI PASS (48438592490); C09.6b.8 razonamiento/creatividad/sistemas/decisiones/síntesis: cinco skills y casos reforzados (43/49); CI PASS (48439514357); C09.6b.9 seis skills adaptativas y casos reforzados (49/49); CI PASS (48440325262); C09.7 conciliación estática de 49 skills/12 perfiles, cuatro skills y dos perfiles corregidos; CI PASS (48440963797); C09.8 medición estática completa (37.399→44.919 tokens en 89 archivos, +20,11 %; eficacia NOT_RUN); C09.9 habilita empaquetado global experimental separado, CI propia pendiente. Siguiente: C05 piloto |
| C05 | Piloto CLI y VS Code: modelo, delegación, escritura, pruebas, continuidad | NOT_RUN; [protocolo](vscode-pilot.md) |
| C06 | Instalación global de usuario, retiro y actualización recuperable | Instalador y recuperación PASS; C06.3 paquete global 0.11.0 y lanzador publicados en rama, CI de distribución PASS (48296407162); runtime pendiente |

## Evidencia vigente
- Evidencia vigente centralizada en [calidad](context-evaluations.md). CI de recuperación C06.2, optimización C08.1 y C08.2 completa (5f849a7) PASS; C08.3 (0d3bd35) PASS; distribución 0.11.0 PASS; C09.1–C09.7 PASS; C09.9 requiere CI propia y artefacto verificado. El piloto aún no se ejecutó en VS Code; modelo y delegación no certificados.
- Base instalable en work/vscode-coordinated-team, PR #1; C09 en research/c09-language-benchmark, aislada. MAIN sin fusionar. No publicar como release certificado; instalación global de usuario es la decisión autorizada, ejecución real en equipo aún pendiente.

## Próxima acción
C09.8 completada sin cambios del núcleo; C09.9: verificar CI y artefacto global experimental 0.12.0, separado de 0.11.0. No confundir revisión documental con eficacia real. Mantener artefacto 0.11.0 intacto. Ejecutar C05 en instalaciones globales sucesivas y fixtures separadas de 0.11.0 y 0.12.0, sin duplicar capacidades, con catálogo, delegación, Goal y continuidad en ambos clientes. MCP, plugins externos y add-ons quedan para fase posterior, tras validar el núcleo. No introducir hooks ni OTel sin carencia reproducible; si el piloto demuestra una, evaluar el mínimo mecanismo nativo. Ejecutar piloto C05 en IDE y CLI antes de certificar o fusionar; usar capacidades nativas antes de añadir infraestructura. Retirar redirecciones solo tras comprobar consumidores. No crear nuevos informes por fase; actualizar este estado y registro de cambios mínimo. Fuentes técnicas y versiones viven en catálogo y referencias; Git conserva historial detallado.

## Cambios materiales recientes
- C09.9 — 2026-12-09: núcleo congelado, empaquetado experimental separado habilitado; CI y artefacto pendientes.
- C09.8 — 2026-12-09: comparación estática de 89 archivos; eficacia real NOT_RUN.
- C09.7 — 2026-12-09: conciliación estática, cuatro skills, dos perfiles y casos afectados reforzados; CI PASS.
- C09.6b.9 — 2026-12-09: seis skills adaptativas y casos reforzados; 49/49 revisadas operativamente, CI PASS.
- C09.6b.8 — 2026-12-09: cinco skills cognitivas y casos reforzados; CI PASS.
- C09.6b.7 — 2026-12-09: cinco skills de implementación, requisitos, diagnóstico, Git y herramientas con procedimientos y aceptación observables; CI PASS.
- C09.6b.6 — 2026-12-09: seis skills de flujo, coordinación, continuidad, contexto y navegación; CI PASS, runtime pendiente.
- C09.6b.5 — 2026-12-09: dos skills Faro/Ágora y escenarios reforzados; CI PASS, runtime pendiente.
- C09.6b.4 — 2026-12-09: seis skills Veritas/Bastión y escenarios reforzados; CI PASS, runtime pendiente.
- C09.6b.3 — 2026-12-09: cinco skills Forja y escenarios reforzados; CI PASS, runtime pendiente.
Historial detallado en Git, incluyendo especialización Atlas/Lumen 0.4.0 y base anterior.
