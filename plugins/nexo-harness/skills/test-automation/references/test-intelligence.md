# Veritas Test Intelligence
Versión 0.1.0 | 2026-12-09

## Estrategia
Por garantía identificar requisito, revisión, frontera, riesgo, estado inicial, estímulo, oráculo observable, fixture, dependencia real/simulada, entorno y criterio. Elegir nivel mínimo que demuestre la propiedad: estática, unidad, contrato, integración, E2E o distribución. No fijar pirámide, cuota o cobertura universal; cobertura de líneas no equivale a garantías. Reutilizar runner y herramientas existentes.

## Unidad y sensibilidad
Oráculo independiente del algoritmo productivo: ejemplos del contrato, tablas, propiedades e invariantes. Probar límites, entradas inválidas, tipos, unidades y estados relevantes. Usar semilla reproducible y datos sintéticos. Mock solo fuera de frontera probada; no verificar exclusivamente llamadas internas. Demostrar sensibilidad mediante defecto reproducido, rojo/verde o contraste focalizado autorizado cuando viable; no modificar producción para forzar fallo. Mutación sobreviviente exige distinguir equivalencia, falta de caso u oráculo débil. Fuzzing solo en fixture aislado con presupuesto y autorización.

## Integración
Usar motor, contrato y autoridad representativos de la garantía. Verificar resultado persistido y efectos indebidos ausentes, no solo respuesta. Para transacción e idempotencia: barreras reproducibles de carrera, misma intención concurrente, clave incompatible, pérdida de respuesta tras commit, reinicio y autorización cruzada. No confundir memoria con disco ni mock con proveedor real. Controlar fixtures, identidades, puertos y recursos exclusivos; limpiar solo lo propio. No inyectar fallos sobre producción.

## E2E
Definir tarea completa y resultado visible/autoridad real, actor, entrada, estado y target. Preferir selectores semánticos y espera por condición observable, no sleeps arbitrarios. Probar navegación, error, foco, recuperación y efectos según criterio. Captura no prueba interacción, lector de pantalla ni persistencia. Conservar primera falla y evidencia sanitizada; evitar repetir hasta verde. Distinguir defecto, entorno, fixture y flakiness; investigar causa.

## Regresión y compatibilidad
Fijar base/candidato, condiciones comparables y efecto esperado. Conservar regresión única; no relajar aserciones o actualizar snapshots para ocultar defecto. Matriz de soporte real: OS, arquitectura/ABI, navegador/WebView, API/esquema, instalación y actualización; probar fallback y garantías entre versiones. Build, emulación, paquete firmado o motor moderno no acreditan runtime de otro target. No borrar datos para hacer pasar actualización. N/A justificado no es PASS.

## Entrega
Identificar selección y número de casos, comandos, revisión, entorno, salida, oráculo y límites. Clasificar PASS/FAIL/BLOCKED/NOT_RUN/NOT_VERIFIED según evidencia. Veritas puede construir tests o corregir código asignado; entonces es autor de ese delta y debe someterlo a comprobación separada. No modificar objeto ni pruebas durante una revisión que deba ser independiente.
