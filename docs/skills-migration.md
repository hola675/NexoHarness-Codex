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

Las 24 referencias son adaptaciones originales de secciones y extractos; no equivalencia semántica exhaustiva. Las fuentes y blobs constan en catálogo. Selección por brecha, no por familia/agente ni carga masiva. Sin dependencias runtime nuevas. Las 25 restantes tienen procedimiento base (incluida la nueva política documental); requieren conciliación transversal y evaluación según necesidad, no expansión de referencias por cuota.

## Evaluación vigente
[49 registros](../evals/skills/cases.json) con activación, exclusión y criterio; 25 escenarios especializados (24 adaptaciones y nueva skill). Son definiciones NOT_RUN, no resultados. El test de inventario comprueba cobertura y unicidad, no comportamiento. Comparar baseline/candidato con mismo modelo, versión, entradas y permisos; distinguir descubrimiento, invocación, consulta, aplicación y efecto probado. Registrar selección, resultado, evidencia, tiempo y uso disponible. C05 piloto de 9 skills, no prueba de las 49. C06 distribución completa debe incluir referencias y evitar duplicación global.

## Política de documentación y calidad
Máximo diez documentos canónicos activos por proyecto; actualizar en sitio, registro histórico mínimo y pruebas focalizadas durante implementación. Integrar regresiones únicas en suite existente y consolidar equivalentes comprobados; QUALITY.md o equivalente único, sin certificados por fase. Referencias de skills son contenido distribuible del producto, no documentos canónicos de gestión. El repositorio heredado aún tiene documentos por consolidar; no afirmar cumplimiento hasta inventario, revisión de enlaces y retiro autorizado.

Siguiente: reconciliar reglas, referencias y catálogo transversal; consolidar documentación propia y distribución. Ver [roadmap](vscode-migration.md).
