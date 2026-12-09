# Catálogo y evaluación de skills
Versión 0.2.0 | 2026-12-09

## Estado vigente
49 skills: 45 adaptaciones de Kilo (13 comunes, 21 especializadas, 5 contextuales, 6 complementarias), 3 previas de Codex y canonical-project-documentation nueva. El [catálogo JSON](../catalog/components.json) es autoridad de identidad, versión, procedencia, licencias y referencias; no duplicar inventario. Origen Kilo: team/skills/README.md blob 108aac305cae65604df6f45829eb1f3ec87550e9. No se alteró ese repositorio ni se incorporó su runtime.

| Especialidad | Skills reforzadas y referencias bajo demanda |
|---|---:|
| Atlas/Lumen | 6 |
| Nexo/Prisma | 5 |
| Forja | 5 |
| Veritas/Bastión | 6 |
| Faro/Ágora | 2 |
| Total | 24 |

Las 24 referencias son adaptaciones originales de secciones y extractos; no equivalencia semántica exhaustiva. Las fuentes y blobs constan en catálogo. Selección por brecha, no por familia/agente ni carga masiva. Sin dependencias runtime nuevas. Las 25 restantes se han conciliado transversalmente (10 comunes, 5 contextuales, 6 complementarias y 4 de entrada/gestión). Se clarificaron fronteras de activación, entrega canónica, pruebas focalizadas e integración, sin referencias nuevas por cuota. Las 49 tienen adaptación documental; la equivalencia funcional y las mejoras de consumo siguen sin acreditarse.

## Descubrimiento y consumo
C08.1: revisión de las 49 descripciones; 13 compactadas con fronteras de activación y 36 conservadas. La descripción debe decir qué hace y cuándo aplica, exclusión solo si discrimina. Los cuerpos especializados y referencias se conservan; skill-authoring incorpora este criterio. Mediciones reproducibles en doctor y evidencia en [calidad](context-evaluations.md), no repetir cifras aquí. No confundir lista de metadatos con carga real ni aumentar presupuesto de Codex sin medir. Mantener catálogo global único y comprobar duplicados efectivos en los dos clientes.

## Política lingüística C09
Decisión del usuario (2026-12-09): inglés técnico compacto estructurado (STE) para prompts, descripciones, instrucciones de agentes y skills; prosa técnica inglesa cuando sea más clara o barata. Respuestas, progreso, documentación y texto de interfaz en español neutro; identificadores/comentarios según convenciones del proyecto y términos/comandos literales intactos. Una regla global en AGENTS.md, sin duplicar traducciones. No crear DSL, abreviaturas opacas ni sustituir TOML/YAML/Markdown nativos.
Preservar alcance, autorización, negaciones, condiciones AND/OR, excepciones, aceptación, evidencia y recuperación. Comparar por archivo contra 0.11.0 congelada; validar formato y referencias, tokenización o200k_base local y criterios funcionales. No aprobar por caracteres ni por tokens; no ampliar permisos ni consumo. La muestra C09 de cuatro fragmentos dio 223 tokens STE vs 308 español original (-27,6%); no extrapolar. [Evidencia](context-evaluations.md).
C09.4b candidato 0.12.0: 49 skills (25 transversales y 24 reforzadas con referencias de Atlas/Lumen, Nexo/Prisma, Forja, Veritas/Bastión y Faro/Ágora), doce perfiles nativos y plantilla global adaptados. Los 24 procedimientos reforzados conservan enlaces a sus referencias originales; la traducción de referencias se reserva a C09.5. Backend y datos mantienen autoridad, identidad durable, incertidumbre, integridad, migración y sincronización. Plataforma conserva compatibilidad de targets, seguridad operativa, integridad de artefactos y medición comparativa. Calidad y seguridad preservan oráculos, revisión independiente, pruebas negativas, autorización, evidencia y límites de auditoría. Investigación y comunicación conservan procedencia, precisión, privacidad, estados inciertos, fuentes canónicas y salida en español. Los perfiles genéricos ya estaban en inglés; se compactan sin cambiar sus fronteras. Scout/reviewer conservan restricciones de solo lectura por instrucción, no sandbox independiente. Las 49 skills tienen instrucciones STE/inglés técnico compacto; repo-harness-assessment conserva origen y licencia MIT, adaptación 0.2.4. Mantener 49 skills/12 perfiles, referencias existentes, máximo diez documentos y pruebas integradas. C09.3 completo con CI PASS; C09.4a PASS; C09.4b completa implementación de las doce restantes, incluida adaptación MIT. C09.5 siguiente: referencias profundas; compatibilidad funcional Codex pendiente. No promover ni redistribuir como estable hasta evaluación.

## Evaluación vigente
[49 registros](../evals/skills/cases.json) con activación, exclusión y criterio; 29 escenarios especializados (24 adaptaciones, nueva skill y cuatro de Goal/continuidad). Son definiciones NOT_RUN, no resultados. El test de inventario comprueba cobertura, unicidad y campos de escenarios especializados, no comportamiento. C08.2 incorpora el ciclo nativo de Goal a las skills existentes de flujo, coordinación, encargo y recuperación; no aumenta el catálogo. Comparar baseline/candidato con mismo modelo, versión, entradas y permisos; distinguir descubrimiento, invocación, consulta, aplicación y efecto probado. Registrar selección, resultado, evidencia, tiempo y uso disponible. C05 utiliza el catálogo de 49 skills instalado globalmente y evalúa tareas representativas; no acredita comportamiento de todas. C06 incluye referencias y licencia; no copiar skills por proyecto ni duplicar marketplace.

## Admisión de componentes
Cada candidato se registra en catalog/candidate-template.json; verificar origen, versión, licencia, brecha, plataforma, dependencias, permisos, red/cuenta, coste y evidencia. Ejecutar `node tools/check-candidate.mjs catalog/candidate-template.json --json`; el checker local (máximo 1 MiB) no instala ni modifica, y READY_FOR_HUMAN_REVIEW no significa aprobado. Unknowns bloquean admisión. No ejecutar instaladores para inspeccionar; mantener secretos fuera. Catálogo JSON es autoridad de componentes incluidos; providers.json, de providers observados.
Antecedentes: A Team/Aegis (MIT) no se copian en bloque por solapamiento; repo-harness-assessment de Agent Harness Skills es adaptación MIT fijada en catálogo y avisos. Context-compress, Playwright CLI y Superpowers no integrados; evaluar solo por brecha, licencia, compatibilidad y fidelidad. Conectores existentes no se duplican; MultiAgent Workforce/TAC Ops Server pendientes de fuentes. El inventario original de 2026-10-26 permanece recuperable en Git (catalog/source-inventory.md, revisión anterior a C07.6).

## Política de documentación y calidad
Máximo diez documentos canónicos activos por proyecto; actualizar en sitio, registro histórico mínimo y pruebas focalizadas durante implementación. Integrar regresiones únicas en suite existente y consolidar equivalentes comprobados; QUALITY.md o equivalente único, sin certificados por fase. Referencias de skills son contenido distribuible del producto, no documentos canónicos de gestión. La política se aplica al repositorio: mapa de diez fuentes activas en README; redirecciones heredadas no contienen estado duplicado. El retiro físico espera comprobar consumidores.

Siguiente: completar migración lingüística por bloques y evaluación real de CLI/IDE. Ver [roadmap](vscode-migration.md).
