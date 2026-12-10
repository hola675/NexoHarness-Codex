# Migración NexoHarness Codex — VS Code
Versión 0.45.0 | 2026-12-10

## Estado y decisión
Superficie operativa elegida por el usuario (2026-12-10): exclusivamente extensión oficial Codex en VS Code Stable, Windows local; GPT-6 Luna/medium configurado. CLI independiente no requerido ni evaluado en este piloto; se conserva compatibilidad prevista del paquete, no certificada. Desktop fuera de alcance. Instalación global de usuario compartida, no por proyecto. Motor y agentes nativos, sin orquestador externo ni API de pago obligatoria. Codex principal dirige, implementa, asigna recursos exclusivos e integra; los nueve especialistas pueden escribir y probar dentro de permisos efectivos, los tres perfiles genéricos sirven de alternativa. Configuración inicial: límite de dos subagentes según configuración existente; comprobar comportamiento real en IDE. No simular delegación ni ampliar permisos. Fuente de referencia: Kilo-Global-Harness, sin copiar su runtime. Evidencia CLI/desktop histórica no certifica IDE.

Base instalable 0.11.0; candidato operativo 0.12.0 (C05 inicial favorable, CORE congelado): 49 skills (45 migradas y 4 adicionales), 24 referencias especializadas, 12 perfiles. [Catálogo](../catalog/components.json) y [evaluación](skills-migration.md). Nueva política transversal: hasta diez documentos canónicos activos, estado vigente e historial mínimo; pruebas focalizadas durante implementación, integración y consolidación en suites existentes, registro único de calidad vigente. Aplicada al propio repositorio mediante diez fuentes activas y redirecciones breves para rutas anteriores; eliminación física pendiente de verificar consumidores.

## Roadmap vivo
| Fase | Entrega | Estado |
|---|---|---|
| C01–C04 | Arquitectura, equipo, skills comunes, continuidad y piloto | Implementado; checks previos PASS; runtime pendiente |
| C07.1–C07.5 | Especialización de nueve agentes y política documental/calidad | Preparada; equivalencia y evaluación funcional pendientes |
| C07.6 | Conciliación transversal y consolidación documental propia | Implementado: diez fuentes activas, 25 skills transversales conciliadas; nueva CI y runtime pendientes |
| C08 | Native First, descubrimiento y consumo | C08.1 PASS; C08.2 Goal, coordinación y recuperación nativas preparadas, CI de procedimientos PASS; runtime pendiente. C08.3 evaluación y resumidor JSONL PASS; sin hooks por defecto; uso real pendiente |
| C09 | Optimización lingüística: STE interno, salidas en español | C09.1 y C09.2 PASS (48301190708); C09.3a Atlas/Lumen PASS (48301816582); C09.3b Nexo/Prisma PASS (48302422912); C09.3c Forja PASS (48303353800); C09.3d Veritas/Bastión PASS (48314417081); C09.3e Faro/Ágora PASS (48315042399); C09.4a PASS (48317007944); C09.4b PASS (48317821066): 49 skills, doce perfiles y AGENTS global. C09.5a PASS (48319133867); C09.5b PASS (48321258002); C09.5c PASS (48325855126); C09.5d PASS (48326818904); C09.5e PASS (48331859406); C09.5f PASS (48334437232); 89 archivos medidos. C09.6a PASS (48339418977): doce perfiles y tres skills. C09.6b.1 Atlas/Lumen PASS (48372274973); C09.6b.2 Nexo/Prisma PASS (48389713453); C09.6b.3 Forja PASS (48393966859); C09.6b.4 Veritas/Bastión PASS (48394578949); C09.6b.5 Faro/Ágora PASS (48395050049); C09.6b.6 flujo/coordinación/contexto PASS (48397031777); C09.6b.7 implementación/requisitos/diagnóstico/Git/herramientas: cinco skills y casos reforzados (38/49 skills revisadas operativamente); CI PASS (48438592490); C09.6b.8 razonamiento/creatividad/sistemas/decisiones/síntesis: cinco skills y casos reforzados (43/49); CI PASS (48439514357); C09.6b.9 seis skills adaptativas y casos reforzados (49/49); CI PASS (48440325262); C09.7 conciliación estática de 49 skills/12 perfiles, cuatro skills y dos perfiles corregidos; CI PASS (48440963797); C09.8 medición estática completa (37.399→44.919 tokens en 89 archivos, +20,11 %; eficacia NOT_RUN); C09.9 paquete experimental separado, CI PASS (48443840905); instalado y verificado en Windows. C05 inicial favorable; comparación A/B pendiente |
| C05 | Piloto VS Code: descubrimiento, delegación, continuidad, Goal, Mini ERP y eficiencia | C05.1–C05.6 ejecutadas según evidencia local aportada; PASS funcional inicial con límites en [calidad](context-evaluations.md). A/B, compactación, pausa/reanudación y perfiles no observados pendientes; CLI no requerido |
| C06 | Instalación global de usuario, retiro y actualización recuperable | Instalador y recuperación PASS; C06.3 paquete global 0.11.0 y lanzador publicados en rama, CI de distribución PASS (48296407162); 0.12.0 CI PASS y 90/90 archivos íntegros en perfil real |
| C10 | Inventario y evaluación de herramientas nativas expuestas | C10.1 conciliado: 415 nombres (402 MCP/17 familias + 13 auxiliares), catálogo exacto registrado; C10.2a autonomía operativa registrada, evaluación local/GitHub preliminar con evidencia C05; C10.2b lectura focalizada en IDE pendiente. Sin instalación de proveedores |
| C11–C13 | MCP, plugins y add-ons por brecha demostrada | Pendientes; no duplicar capacidades del host |

## Evidencia vigente
- Evidencia vigente centralizada en [calidad](context-evaluations.md). CI de recuperación C06.2, optimización C08.1 y C08.2 completa (5f849a7) PASS; C08.3 (0d3bd35) PASS; distribución 0.11.0 PASS; C09.1–C09.7 PASS; C09.9 CI PASS (48443840905); C05 local informado por el usuario: instalación, descubrimiento, delegación, continuidad documental, Goal y Mini ERP favorables. Evidencia y límites en calidad; no certificación integral.
- Base instalable en work/vscode-coordinated-team, PR #1; C09 en research/c09-language-benchmark, aislada. MAIN sin fusionar. No publicar como release certificado; instalación global de usuario es la decisión autorizada, ejecución inicial en equipo informada; no publicar como release certificada.

## Próxima acción
C10.2b: conservar el entorno sin aprobaciones rutinarias elegido por el usuario, registrar permisos efectivos sin alterarlos y verificar lectura focalizada GitHub en IDE; aprovechar evidencia local C05 y evaluar investigación/diseño/documentación solo si un entregable lo requiere. Autonomía dentro de misión autorizada, no ampliación automática de permisos/coste. Inventario C10.1 registrado en providers.json; nombres expuestos no implican conexión, autenticación, permisos, coste o funcionamiento. Clasificación y criterios en calidad. No invocar conectores por catálogo completo ni instalar duplicados; prueba de lectura acotada con autorización y coste conocido. C10.3 asignación por especialistas y C10.4 brechas a partir de evidencia; C11–C13 admisión selectiva. Sin hooks, OTel, servicios nuevos o cambios del CORE. Comparación A/B y comprobaciones pendientes quedan abiertas, no bloquean uso experimental. MAIN y base 0.11.0 preservados; no promover ni fusionar automáticamente. No crear documentos adicionales por fase.

## Cambios materiales recientes
- C10.2a — 2026-12-10: preferencia de autonomía sin aprobaciones rutinarias registrada, evaluación de ingeniería/GitHub delimitada; CI C10.1 PASS (48592725582). CORE/config intactos.
- C10.1 — 2026-12-10: inventario exacto de 415 nombres conciliado, 17 familias host-managed no incluidas, triage C10.2 iniciado; CORE sin cambios.
- C05/C10.1 — 2026-12-10: evidencia de instalación y piloto VS Code registrada, auditoría de eficiencia cerrada, inventario nativo iniciado; CORE sin cambios.
- C09.9 — 2026-12-09: núcleo congelado, empaquetado experimental separado; CI y artefacto PASS (48443840905).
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
