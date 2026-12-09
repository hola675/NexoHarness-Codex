# Accesibilidad — interacción y evidencia

Versión 0.1.0 | 2026-12-09

Para web usar WCAG 2.2 AA como referencia cuando aplique; comprobar alcance y excepciones. APG es guía de patrones, no certificación. Referencia de origen: https://www.w3.org/TR/2024/REC-WCAG22-20241212/

| Garantía | Comprobación focalizada |
|---|---|
| Nombre y semántica | Etiqueta persistente, nombre/rol/valor, encabezados, idioma, alternativas y anuncio de estados. |
| Contraste | Texto normal 4.5:1, grande 3:1; información necesaria de controles y gráficos 3:1 según criterio y excepciones. Medir fondo compuesto y extremos de gradiente/imagen. |
| Teclado y foco | Recorrido real, foco visible y no totalmente oculto; diálogo con foco inicial, salida y retorno lógico. ARIA no implementa teclado. |
| Adaptación | Texto al 200%, reflow a 320 CSS px de ancho en scroll vertical cuando aplica, espaciado y objetivo de 24×24 CSS px según excepciones de 2.5.8; mayor si contexto táctil lo requiere. |
| Entrada y movimiento | Alternativa a arrastre cuando requerida, no destellos peligrosos, pausa según criterio; reduced motion y forced colors cuando compatibles. |

Crystal World: estabilizar superficie cuando transparencia impida contraste; conservar foco, lectura y estados sin efectos. No depender solo de brillo, color o posición. En cambio de perfil mantener orden, semántica y acción. Para operación incierta anunciar estado fiel y acción segura; no ofrecer reintento sin contrato. No presentar control deshabilitado como autorización real.

Distinguir análisis de código, árbol accesible, automatización, teclado/manual, lector de pantalla real y usuarios. Registrar criterio, entorno, pasos, observado/esperado e impacto. Cero alertas no prueba conformidad; una captura no prueba foco. Si no hay acceso, declarar criterio afectado NOT_RUN o NOT_VERIFIED. Revisor que modifica vuelve a someter el delta a comprobación separada.
