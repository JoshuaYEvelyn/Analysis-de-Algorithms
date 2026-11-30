# EngineSearch-Core — E3
ICC006 · Equipo 4 · E3-v1.0

Integrante: Jochua Miguel Sanchez Leana M045405 (según identificación proporcionada).
Repositorio: [agregar enlace real accesible al profesor].

## Ejecutar
Python 3.10 o posterior. No requiere instalar paquetes. Desde la carpeta raíz:

```bash
python main.py
python -m mediciones.benchmark_final
python -m pruebas.test_e3
```

El benchmark regenera los CSV y las mediciones; las pruebas finales leen esos resultados. Ya se incluyen resultados de una ejecución real. Los tiempos pueden cambiar según el equipo. Si se vuelven a medir, actualizar el informe para reflejar los datos nuevos. No usar `python -O` para las pruebas (desactiva assert).

Menú: buscar, cargar CSV, ranking, diagnóstico o salir. Prueba `busca`, `python`, `pythom`, `inexistente`, `ausente124906` (falso positivo Bloom), ranking 5 y la carga de `datos/invalido_duplicado.csv` (el estado previo se conserva). `pythom` devuelve [] y sugiere python a distancia 1. Si existe la palabra, no hay sugerencias. El adaptador expone cargar, buscar, ranking y sugerir.

## Archivos
- `main.py`: núcleo E1, integración E2 y sugerencias E3.
- `estructuras_e2.py`: hash, Bloom y Counting Sort propios.
- `levenshtein.py`: matriz de distancias por programación dinámica.
- `datos/`: CSV de referencia, corpus adicional, entradas inválidas y generador final.
- `pruebas/`: adaptador, regresión E1/E2, pruebas E3, salida y trazabilidad final (54 comprobaciones; T01–T22).
- `mediciones/`: benchmark preliminar histórico y benchmark final; corpus A/B (100, 500, 1000), adversarial C; CSV de repeticiones, resumen y entorno.
- `informe_final.pdf`: evidencia de E3; PDFs anteriores se conservan como histórico.
- `bitacora_contribuciones.md`: bitácora E3 para personalizar con fechas y aportaciones reales.
- `guion_video.md`: guía para grabación real de 5–7 minutos; `video_o_enlace.txt` pendiente.

## Delta E2 → E3
Se mantiene el comportamiento de E1/E2 y sus pruebas. Se añade Levenshtein, sugerir y búsqueda con sugerencia, se habilita el adaptador y se actualiza el menú. Se añade benchmark con tres escalas de dos familias, escenario adversarial, medición separada de memoria, ranking y sugerencias. Se corrigió la expectativa de T20: gasa tiene distancia 3 de bato y se excluye. No fue necesario cambiar el núcleo de E2. Las fechas de la bitácora no se inventaron.

La referencia reproduce los seis registros de Parte B y Documentos de Referencia; no se cuenta con el archivo binario original. Se usó ChatGPT para generar implementación inicial, pruebas y documentación. Confirmar modalidad individual con el docente; revisar código, completar reflexión personal, repositorio y grabar video antes de entregar.
