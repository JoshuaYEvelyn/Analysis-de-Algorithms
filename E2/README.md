# EngineSearch-Core — E2
ICC006 · Equipo 4 

Integrante: Jochua Miguel Sanchez Leana M045405. Repositorio: [enlace real accesible al profesor].

## Ejecutar
Python 3.10 o posterior. Sin dependencias externas. Desde la carpeta raíz:

```bash
python main.py
python -m pruebas.test_e2
python -m mediciones.benchmark
```

El programa carga el CSV de referencia; menú: buscar en los cuatro modos, cargar CSV, ranking, diagnóstico o salir. Prueba `busca`, `python`, `inexistente`, ranking 5 y el diagnóstico. Carga `datos/invalido_duplicado.csv` y comprueba que `python` sigue disponible. `ausente124906` es un falso positivo Bloom del corpus de referencia, pero la búsqueda exacta devuelve [].

## Archivos
- `main.py`: núcleo E1 conservado e integración E2.
- `estructuras_e2.py`: tabla hash encadenada, Bloom y Counting Sort propios.
- `pruebas/interfaz_evaluacion.py`: cargar, buscar (lineal, avl, hash, bloom_hash), ranking; sugerir reservado a E3.
- `pruebas/test_engine_search.py` y `test_e2.py`: regresión E1 y nuevas pruebas; `resultados.txt` contiene ejecución real.
- `datos/`: CSV de referencia reconstruido de la Parte B, corpus adicional y cuatro CSV inválidos, conservados de E1.
- `mediciones/benchmark.py`: genera dos tamaños de corpus con semilla 2026, verifica igualdad, mide 7 repeticiones y guarda `resultados.csv` (ns por operación; Q=0 significa construcción por corrida). Los dos CSV generados y `entorno.txt` se incluyen.
- `E2_Evidencias_EquipoXX.pdf`: evidencia y análisis de E2; PDF E1 conservado como histórico, no como evidencia de la nueva versión.

## Delta respecto a E1
Se conserva el lector, normalización, índice, rotaciones y pruebas E1. Se extrae `AVL.localizar` para separar localización de copia del posteo (la salida pública no cambia). Se amplía la carga atómica para incluir tabla y Bloom; se añade ranking y menú. No se implementa Levenshtein ni se exige el benchmark final E3.

El CSV reproduce los seis registros de la tabla oficial; no se dispone de archivo original para comparar bytes. Completar identificación, enlace, número de equipo y bitácora con actividades reales; confirmar modalidad individual y entrega fuera de plazo con el profesor. Se utilizó ChatGPT para la implementación inicial, pruebas y documentación; revisar, ejecutar y ajustar según las reglas del curso.
