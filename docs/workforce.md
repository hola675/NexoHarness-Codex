# Equipo de ingeniería Codex

Codex principal conserva dirección, integración y aceptación. Perfiles en .codex/agents; roles auxiliares son alternativa, no una segunda jerarquía. Todos los especialistas pueden leer, implementar, probar y corregir dentro de asignación y permisos efectivos.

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
| nexo-scout / nexo-reviewer / nexo-worker | Exploración, revisión o implementación auxiliar según perfil |

## Trabajo coordinado
- Directo para cambios cohesivos pequeños; especialista por competencia; paralelo solo con entradas listas y escrituras sin conflicto. Secuenciar contratos compartidos.
- Encargo: objetivo, entradas, recurso exclusivo, aceptación, dependencias y retorno. Un escritor por recurso, incluyendo índice, lockfile, fixtures y bases.
- El principal verifica e integra resultados reales, libera dependientes listos y continúa hasta el objetivo o bloqueo localizado. No simular agentes. El límite configurado es dos; comprobar semántica real del runtime. Preferencia Luna si disponible, sin fijar modelo por perfil.
- El revisor puede corregir como escritor asignado; si independencia es requisito, otro agente/coordinador independiente comprueba el delta. No certificar cambios propios por cambiar de sesión o nombre.
- Pruebas focalizadas durante implementación; al integrar, suite existente, regresiones únicas y gates. Actualizar documentación canónica existente y evidencia mínima, sin informes por agente/fase.
- Si falta un perfil o herramienta, resolver directo o secuencialmente y declarar limitación. No ampliar permisos por delegación.

Fuente de perfiles y versiones: catálogo y TOML. [Arquitectura](architecture.md), [instalación](installing.md), [piloto](vscode-pilot.md). Descubrimiento e invocación requieren prueba real.
