---
name: focused-testing
description: "Selecciona y mantiene pruebas proporcionales al impacto, detecta regresiones y valida entregas; usar ante cambios materiales, auditoría de pruebas o release."
---

<!-- Versión 0.2.0 | 2026-12-09 -->

# Calidad continua

En el primer trabajo material del proyecto identifica sus pruebas, scripts, CI y garantías obligatorias. Reutiliza evidencia reciente válida; no impongas un marcador nuevo, runner o auditoría global por rutina. Para proyecto sin pruebas, establece comprobaciones mínimas y declara cobertura pendiente. Distingue defectos previos de regresiones nuevas.

Selecciona la comprobación fiable de menor coste por criterio y delta: análisis estático, tipos, unidad, contrato, integración, UI/E2E o distribución según corresponda. Amplía por cambios compartidos, datos, seguridad, dependencias o incertidumbre. Ejecuta las puertas obligatorias del proyecto; no sustituyas integración real por mocks. Verifica selección, casos, resultado y entorno; cero casos, skips, timeouts o salida parcial no prueban la garantía. Usa fixtures y recursos aislados para concurrencia; evita producción y efectos externos sin autorización.

Consolida pruebas redundantes solo si preservan garantías, negativos, frontera, observables y capacidad de detectar regresión. Una prueba unitaria y una E2E pueden ser complementarias. Conserva regresiones únicas, plataformas y recuperación; no borres pruebas, relajes aserciones o repitas hasta verde para ocultar fallos. Si equivalencia es incierta, conserva la prueba. Para reducciones materiales requiere verificación separada.

Registra PASS, FAIL, BLOCKED o NOT_RUN por criterio, con comando, resultado, revisión y entorno material. Reusa evidencia solo si sigue aplicando al objeto y dependencias; no repitas por cada agente. Veritas puede construir tests y corregir defectos asignados; si modifica el objeto revisado, el principal u otro revisor comprueba después. El cierre exige resultados verificables o una limitación explícita, no el mero retorno del agente.

## Conocimiento bajo demanda

Adopción de calidad, vigencia de evidencia, reducción de redundancias y selección por impacto. Consulta [referencia especializada](references/quality-baseline.md) únicamente cuando corresponda. Selecciona secciones pertinentes; no cargar todas por rutina. Distingue autoría, revisión y evidencia real.
