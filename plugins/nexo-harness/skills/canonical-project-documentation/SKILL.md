---
name: canonical-project-documentation
description: "Establece, consolida y mantiene hasta diez documentos canónicos activos por proyecto; usar al iniciar o retomar un proyecto, cambiar requisitos, arquitectura, contratos, operación o estado material, o detectar documentación duplicada, extensa, contradictoria u obsoleta. No crear informes por tarea ni aplicar a entregables externos o consultas simples."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Documentación canónica viva

## Reglas
- Máximo 10 documentos canónicos activos por proyecto, incluyendo README y AGENTS.md raíz si existen. Menos es preferible. No crear los diez por plantilla; agrupar temas afines sin formar un monolito. No eludir el límite con anexos, subcarpetas, índices, documentos por fase, copias o archivos de continuidad.
- Un tema tiene una fuente de verdad y propietario. Reutilizar nombres, ubicaciones y mecanismos existentes; enlazar desde otros documentos, no repetir. README puede ser mapa compacto; no crear índice separado.
- Mantener estado vigente, requisitos/decisiones aplicables, contratos actuales, evidencia y pendientes reales. Sustituir texto obsoleto en su sitio. No acumular diarios de sesión, planes completados, transcripciones, versiones duplicadas o reportes por tarea.
- Historial mínimo: fecha/revisión, qué cambió y por qué si necesario, impacto y enlace a commit/PR/evidencia. Pauta: hasta cinco entradas recientes por documento o registro común breve; preservar decisiones antiguas vinculantes, requisitos de auditoría y trazabilidad necesaria. Git conserva historial detallado cuando existe; no inventar historial ni borrar evidencia requerida.
- Brevedad por propósito: resumen primero, secciones enfocadas, tablas compactas, enlaces al código/contrato/test real. Orientación no rígida: 50–150 líneas, revisar al superar 200. No eliminar información necesaria por cuota. Si diez y contenido indispensable entran en conflicto, consolidar sin pérdida, señalar bloqueo y elevar excepción; no crear el undécimo activo por iniciativa propia.
- No cuentan código/configuración, schemas y artefactos generados con autoridad propia, licencias/avisos legales, evidencias de prueba requeridas, documentación de terceros ni entregables externos. No usar exclusiones para esconder duplicación interna. AGENTS.md de subárbol con política canónica independiente cuenta; punteros breves sin contenido duplicado no crean fuente nueva. La documentación de certificación interna sí cuenta; utilizar QUALITY.md o equivalente.

## Roles candidatos, no plantilla obligatoria
1. AGENTS.md — reglas de ingeniería y coordinación.
2. README.md — propósito, arranque y mapa canónico.
3. PROJECT.md — alcance, requisitos, reglas de negocio y aceptación.
4. ARCHITECTURE.md — estructura, decisiones y fronteras.
5. DATA.md — modelo, autoridad, invariantes y evolución de datos.
6. INTEGRATIONS.md — contratos, API/IPC, consumidores y compatibilidad.
7. DESIGN.md — experiencia, identidad, tokens y accesibilidad.
8. QUALITY.md — estrategia, garantías, pruebas, certificación interna y evidencia vigente.
9. OPERATIONS.md — build, instalación, configuración, seguridad y recuperación.
10. PROJECT-STATE.md — avance, roadmap vivo, bloqueos, siguiente acción y registro mínimo de cambios.

Adaptar nombres y combinar roles compatibles en proyectos pequeños. No duplicar roadmap y PROJECT-STATE; si existe CHANGELOG necesario, integrarlo en registro breve o asignarle uno de los diez cupos. Conservar obligaciones legales y de auditoría.

## Procedimiento
1. Identificar raíz, alcance y documentos internos existentes; registrar roles, rutas, propietarios, vigencia y solapamientos en el mapa existente. No asumir que todos los Markdown son canónicos ni que los más recientes son verdaderos.
2. Seleccionar fuente por autoridad y evidencia. Clasificar conservar/actualizar/consolidar/retirar candidato. Contrastar enlaces, consumidores, contratos y obligaciones antes de retirar; si no se puede acreditar eliminación segura, usar puntero breve a fuente vigente e historial Git, sin duplicar contenido. Retirar el puntero cuando se compruebe que ya no tiene consumidores. no borrar, mover o sobrescribir archivos ajenos sin autorización de alcance. Si el proyecto ya supera diez, no añadir otro; reducir de forma segura por incrementos. Mientras haya bloqueo, declarar cantidad y plan pendiente, no afirmar cumplimiento.
3. Actualizar solo fuentes afectadas al cerrar un incremento material: estado observado, revisión, garantías comprobadas, pendientes y próxima acción. Si resultado incierto, conservar identidad y estado. Un escritor por documento; especialistas aportan evidencia y Ágora consolida si asignado.
4. Verificar inventario <=10, roles únicos, enlaces válidos, consistencia con código/contratos/CI, ausencia de información obsoleta y secretos, registro mínimo y posibilidad de retomar. Comprobar conservación de garantías y evidencia. No contar revisión estática como ejecución.
5. Entregar cantidad, rutas afectadas, material consolidado, evidencia, bloqueos y siguiente acción. No crear otro informe para justificar mantenimiento.

Al iniciar/retomar, leer instrucciones, mapa y estado vigente; consultar otros documentos solo por necesidad. Contrastar realidad del repositorio. Git/PR y referencias de pruebas son historial recuperable; no cargar historial completo. focused-testing gobierna selección, consolidación y evidencia de pruebas; esta skill gobierna ubicación, concisión y vigencia documental.
