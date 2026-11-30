# EngineSearch-Core — E1
ICC006 · Equipo 4 ·

Integrantes: Jochua Miguel Sanchez Leana M045405.
Repositorio: https://github.com/JoshuaYEvelyn/Analysis-de-Algorithms

## Ejecutar
Desde la carpeta que contiene `main.py`, con Python 3.10 o superior:

```bash
python main.py
python -m pruebas.test_engine_search
```

No se instala ninguna dependencia. El programa carga `datos/documentos_referencia.csv` al iniciar. Opción 1: buscar una palabra (muestra lineal y AVL). Opción 2: cargar otro CSV. Opción 0: salir. Una carga inválida conserva los datos anteriores.

Demostración: buscar `busca`, `python` e `inexistente`; cargar `datos/invalido_corrupto.csv` y volver a buscar `python`. Después cargar `datos/corpus_adicional.csv` y buscar `eco`.

## Archivos
- `main.py`: datos, normalización, índice, AVL y consola.
- `pruebas/interfaz_evaluacion.py`: `cargar(ruta)` y `buscar(termino, modo)` (lineal, avl). Las firmas `ranking(k)` y `sugerir(termino, max_dist=2)` quedan sin implementar; son de E2 y E3.
- `pruebas/test_engine_search.py`: T01–T08 y T14–T16; 21 comprobaciones.
- `datos/`: CSV de referencia reconstruido de la Parte B, un corpus adicional y cuatro CSV inválidos.
- `E1_Evidencias_EquipoXX.pdf`: contrato, diagrama, trazas, pruebas y análisis.
- `bitacora_contribuciones.md`: registrar contribuciones y revisiones reales.

El CSV de referencia se creó en UTF-8 con los seis registros de Parte B, sección 3. No se dispone de un CSV original para comparar bytes. El índice usa un diccionario para el mapa lógico; el AVL es propio e independiente de dicho diccionario en sus consultas.

Antes de entregar, completar identificación, repositorio y bitácora; sustituir XX por el número real del equipo en los nombres del ZIP y PDF. Revisar y ejecutar las pruebas localmente. Se utilizó ChatGPT como apoyo de elaboración y revisión; los integrantes deben comprobar, adaptar y poder explicar el código conforme a las reglas del curso. No incluye E2 ni E3.
