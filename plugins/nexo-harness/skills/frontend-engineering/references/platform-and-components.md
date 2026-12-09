# Crystal Engineering — implementación y adaptación

Versión 0.1.0 | 2026-12-09

Recuperar contrato de diseño y stack/target confirmado; no migrar framework por estética. Construir base funcional primero. HTML nativo, CSS y primitivas existentes; dialog, popover, grid, contenedores, filtros y color moderno solo con soporte comprobado. Para motor antiguo, fallback semántico y posicionamiento compatible; @supports no demuestra comportamiento. Evitar que valor moderno inválido en variable CSS anule fallback.

Materializar tokens y componentes canónicos sin clonar por tema. Premium con borde interior/exterior, luces y sombra de contacto coherentes; Professional reduce filtros; Lite conserva superficie sólida. Separar tema, perfil de coste, viewport, entrada y preferencia. Conservar marca, contenido, nombres accesibles, acciones y orden de foco. No aplicar blur global ni animar layout costoso sin evidencia. Assets con dimensiones reservadas, fuentes fallback, formatos y derechos confirmados. Carga diferida solo si no perjudica contenido crítico.

Al cambiar perfil/tema/tamaño, conservar estado de formulario y todas las operaciones pendientes; no reiniciar efectos por remontaje. Timeout, cancelación de observación o cierre WebView no cancelan efecto. Persistir identidad mediante autoridad de dominio autorizada; no confundir caché con confirmación. Mantener proyección confirmada e intenciones pendientes, reconciliar tras recarga, no recuperar permisos revocados. No reenviar sin garantía efectiva de deduplicación o ausencia acreditada de efecto y ejecutor previo, con autorización vigente.

Comprobar motor real (por ejemplo Chromium 61 y 120 si son targets del proyecto), Tauri/WebView, Android/TPV, entrada táctil/teclado y recursos. No extrapolar un navegador moderno a otro motor. Probar base sin filtro, perfil enriquecido, cambio dinámico, reduced motion, contenido largo, foco, fallo de asset, estados y pendientes. Medir arranque, memoria o render cuando impacto material; no inventar FPS. Si dispositivo o renderer no disponible, distinguir build, revisión estática y runtime NOT_RUN. Entregar incremento, contratos, fallback y evidencia.
