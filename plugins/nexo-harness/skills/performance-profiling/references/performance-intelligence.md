# Forja Performance & Observability Intelligence
Versión 0.1.0 | 2026-12-09

## Contrato de medición
Definir operación/unidad de trabajo, target/dispositivo, revisión, debug/release, dataset sintético o autorizado, escenario, concurrencia, duración, calentamiento, caché fría/caliente, red, energía y temperatura cuando materiales. Presupuesto aprobado por dimensión; no inventar SLO. Baseline antes del cambio cuando viable. Registrar instrumento, versión, intervalo, unidades, tamaño de muestra, reloj y overhead. Comparar igual carga y resultado funcional; incluir errores, descartes, timeouts y throughput ofrecido/completado. Percentiles solo con muestra y método suficientes; no promediar percentiles de grupos sin distribución. Distinguir ruido y thermal throttling; una ejecución no prueba mejora.

## Localizar cuello de botella
- CPU alta: proceso/hilo, utilización vs saturación, tiempo activo/espera; distinguir porcentaje por núcleo de capacidad total.
- CPU baja y lentitud: espera, locks, I/O, cola, red y dependencias. Sampling/flame graph muestra distribución de muestras, no causa automática.
- Memoria: residente vs virtual, heap/retención, presión y crecimiento bajo operación repetida; caché útil no equivale a fuga.
- Disco/DB: latencia, cola, locks, consulta y plan; EXPLAIN ANALYZE puede ejecutar operación, usar entorno autorizado con Prisma.
- Red: separar DNS, conexión, proxy, TLS, protocolo y aplicación; no relajar seguridad.
- UI/arranque: frame timing, hilo principal, layout/paint, IPC, Rust y dependencias, frío/caliente. Profiler web no mide toda app Tauri.
- Hardware limitado: medir target, ABI/WebView, RAM, espacio y batería/temperatura; no extrapolar equipo potente.

## Instrumentos y observabilidad
Seleccionar instrumento existente autorizado por hipótesis: temporización, métricas de proceso, sampling, trazas, plan, renderer o perfil Android (adb/dumpsys/Perfetto si disponibles y autorizados). No instalar, elevar ni capturar procesos ajenos por rutina. Medir overhead. Telemetría persistente solo por brecha demostrada y autorización: unidades, identificadores no sensibles, cardinalidad acotada, intervalo, muestreo, retención y acceso. No incluir payloads, tokens, datos personales ni exportar perfiles sin permiso. Correlación no prueba causalidad; ausencia de log no demuestra ausencia de fallo.

## Corrección y evaluación
Elegir hipótesis discriminante y menor cambio; asignar al propietario del componente. No añadir caché, índices, colas, hilos, GPU o dependencias por moda. Considerar invalidación, coste de escritura, memoria, energía, accesibilidad y errores. Preservar autorización, semántica, durabilidad y límites. Comparar antes/después en condiciones equivalentes y comprobar regresiones funcionales; gate según presupuesto y variabilidad observada. Si mejora una dimensión y empeora otra, comunicar trade-off. Sin baseline comparable, no afirmar ganancia. Sin entorno real, separar hipótesis estática de NOT_VERIFIED. Entregar método, muestras, unidades, revisión, perfiles sanitizados, hipótesis, cambio, resultado y límites. No ejecutar carga ni fallos en producción sin autorización específica.
