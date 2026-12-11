# Equipo de ingeniería Codex

Codex principal conserva dirección, integración y aceptación. Perfiles fuente en .codex/agents del harness; instalación en CODEX_HOME/agents del usuario; roles auxiliares son alternativa, no una segunda jerarquía. Todos los especialistas pueden leer, implementar, probar y corregir dentro de asignación y permisos efectivos.

| Perfil | Responsabilidad |
|---|---|
| team-atlas | Arquitectura, requisitos y decisiones |
| team-lumen | UX/UI, Crystal World, frontend, accesibilidad |
| team-nexo | Backend, dominio, API e integraciones |
| team-prisma | Datos, SQLite, migración, sincronización |
| team-forja | Plataforma, herramientas, build, CI y distribución |
| team-faro | Investigación, fuentes, compatibilidad, PoC asignada |
| team-veritas | Calidad, pruebas y corrección de defectos |
| team-bastion | Seguridad, amenazas y mitigación |
| team-agora | Documentación canónica, comunicación y UX writing |
| team-kronos | SEO técnico, estrategia de contenido y GEO basado en evidencia |
| nexo-scout / nexo-reviewer / nexo-worker | Exploración, revisión o implementación auxiliar según perfil |

## Guía operativa de perfiles (C09.6a)
Los trece perfiles (diez especialistas y tres auxiliares; versiones vigentes en catálogo) definen misión, procedimiento, rutas condicionales a skills existentes y aceptación observable. No cargar todo el repertorio ni confundir nombre de skill con invocación. El encargo señala objetivo, entradas autorizadas y oráculo; el especialista selecciona procedimientos pertinentes y devuelve evidencia. Perfil orienta, skill desarrolla el método y referencia aporta conocimiento profundo. Lumen conserva la identidad del proyecto; Crystal World y sus perfiles visuales se aplican si están adoptados. Atlas distingue reglas comerciales no resueltas de criterios de aceptación. Las alternativas genéricas conservan fronteras de lectura/escritura. Comprobación de rutas estática; eficacia en Codex NOT_RUN.


## Kronos: fuentes operativas y límites
Kronos es dueño del diagnóstico SEO/Search Intelligence, GEO/AEO, SEO local, estrategia de contenidos y lectura de Search Analytics autorizada; no reemplaza a los dueños de arquitectura, UI, backend, datos, plataforma, investigación, seguridad, pruebas o edición listados arriba. Buscar documentación primaria actual al investigar políticas: [Google SEO Starter](https://developers.google.com/search/docs/fundamentals/seo-starter-guide), [AI features guidance](https://developers.google.com/search/docs/fundamentals/ai-optimization-guide), [robots.txt](https://developers.google.com/search/docs/crawling-indexing/robots/intro), [canonical](https://developers.google.com/search/docs/crawling-indexing/consolidate-duplicate-urls), [JavaScript SEO](https://developers.google.com/search/docs/crawling-indexing/javascript/javascript-seo-basics), [sitemaps](https://developers.google.com/search/docs/crawling-indexing/sitemaps/build-sitemap), [LocalBusiness data](https://developers.google.com/search/docs/appearance/structured-data/local-business), [Search Console reports](https://developers.google.com/search/docs/monitor-debug/search-console-start), [OpenAI crawler controls](https://developers.openai.com/api/docs/bots), [Bing Webmaster Guidelines](https://www.bing.com/webmasters/help/webmaster-guidelines-30fba23a) y [Bing AI Performance](https://www.bing.com/webmasters/help/ai-performance-9f8e7d6c) (consultados 2026-12-10). Google treats AI search eligibility as dependent on normal Search technical eligibility and does not guarantee indexing/serving; OpenAI distinguishes OAI-SearchBot for Search from GPTBot training controls; Bing's citation analytics are sampled/observational, not rankings or causal attribution. Re-check current source for each task. No source establishes this project's actual rankings, citations or traffic.

## Selección de modelo y esfuerzo
Preferencia del usuario: GPT-6 Luna para tareas acotadas y de alto volumen. GPT-6.2 Sol/Astra son candidatos para coordinación o problemas difíciles cuando cliente y cuenta los ofrezcan; GPT-6.1 Sol es candidato de compatibilidad común. No sustituir Luna ni fijar ID de modelo global sin autorización. Configuración nativa permite model/model_reasoning_effort por agente o defaults de spawn; comparar calidad, retrabajo y consumo antes de aplicar. Ultra no está disponible para Luna; la delegación nativa explícita es distinta. Cuatro subagentes más el principal no equivalen a menor consumo ni a aislamiento. [Modelos](https://learn.chatgpt.com/docs/models) y [selección](https://learn.chatgpt.com/docs/model-selection).

## Trabajo coordinado
- Directo para cambios cohesivos pequeños; especialista por competencia; paralelo solo con entradas listas y escrituras sin conflicto. Secuenciar contratos compartidos.
- Encargo: objetivo, entradas, recurso exclusivo, aceptación, dependencias y retorno. Un escritor por recurso, incluyendo índice, lockfile, fixtures y bases.
- El principal verifica e integra resultados reales, libera dependientes listos y continúa hasta el objetivo o bloqueo localizado. No simular agentes. El límite fuente autorizado es cuatro hilos de subagente abiertos, excluye principal según documentación oficial; comprobar configuración efectiva en runtime. No ocupar todos por defecto; priorizar ruta crítica, trabajo independiente y revisión estable. Intercambio mínimo de contratos, revisión, evidencia y bloqueos por mensajes nativos coordinados por el principal; confirmar recepción, liberar dependientes por disponibilidad y cerrar hilos conciliados. Máximo dos ramas de trabajo adicionales a MAIN. Preferencia Luna si disponible, sin fijar modelo por perfil. Preferir agentes default/worker/explorer nativos como fallback; los tres perfiles genéricos se conservan en instalación global por compatibilidad, sujetos a evaluación antes de retiro.
- El revisor puede corregir como escritor asignado; si independencia es requisito, otro agente/coordinador independiente comprueba el delta. No certificar cambios propios por cambiar de sesión o nombre.
- Pruebas focalizadas durante implementación; al integrar, suite existente, regresiones únicas y gates. Actualizar documentación canónica existente y evidencia mínima, sin informes por agente/fase.
- Si falta un perfil o herramienta, resolver directo o secuencialmente y declarar limitación. No ampliar permisos por delegación.
- Goal nativo solo para objetivos prolongados elegidos por el usuario. El principal mantiene aceptación, criterios y estado; especialistas reciben unidades, no Goals separados. Usar espera, seguimiento y cierre de hilos nativos si están expuestos; reutilizar contexto relacionado y verificar cupo/efectos antes de reasignar.
- Pausa/cancelación no demuestra cese de escritores; no abrir nuevas unidades tras pausa y reconciliar efectos antes de reanudar. Preferir misma sesión para recuperación; tras compactación o reapertura recuperar solo información material ausente desde estado canónico. No iniciar nuevos Goals automáticamente.

Guías: [Goal](https://learn.chatgpt.com/docs/long-running-work) y [subagentes](https://learn.chatgpt.com/docs/agent-configuration/subagents). Comportamiento real pendiente del piloto.

Fuente de perfiles y versiones: catálogo y TOML. [Arquitectura](architecture.md), [instalación](installing.md), [piloto](vscode-pilot.md). Descubrimiento e invocación requieren prueba real.
