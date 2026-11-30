# Bitácora de contribuciones — E3
Equipo: 4  
Integrante 1: Jochua Miguel Sanchez Leana M045405

## Registro de actividades

27/11/2026

Hoy toca revisar los documentos para la última entrega del proyecto. Tendremos que incorporar la distancia de Levenshtein, terminar las pruebas y comparar el rendimiento de los algoritmos. Seguiré utilizando la misma idea de las entregas anteriores, procurando hacer todo lo más simple posible.

27/11/2026

Se utilizará el programa de E2 como base. Con apoyo de ChatGPT se incorporó el algoritmo de Levenshtein utilizando una matriz para calcular cuántos cambios se necesitan para transformar una palabra en otra.

27/11/2026

Se agregó la función de sugerencias. Cuando una palabra no exista, se buscarán palabras parecidas con una distancia máxima de dos cambios. Si la palabra existe, se mostrarán sus documentos sin sugerencias.

27/11/2026

Se actualizó el adaptador de evaluación y el menú del programa. Se conservaron las búsquedas lineal, AVL, hash, Bloom y el ranking de las entregas anteriores.

27/11/2026

Con ayuda de ChatGPT se prepararon las pruebas que faltaban de E3 y se volvieron a ejecutar las pruebas anteriores. En la ejecución asistida se corrigió un resultado esperado: gasa queda a tres cambios de bato, por lo que no debe sugerirse. Después de corregir la prueba, se obtuvieron 54 comprobaciones correctas.

28/11/2026

Se prepararon dos familias de corpus con 100, 500 y 1000 documentos. En una aumenta la cantidad de documentos manteniendo las mismas palabras distintas y en la otra aumenta la cantidad de palabras distintas. También se preparó un caso de muchas colisiones y frecuencias desiguales.

28/11/2026

Se realizaron mediciones de construcción, búsqueda, memoria, ranking y sugerencias con siete repeticiones. Con apoyo de ChatGPT se organizaron los resultados y se compararon los métodos según el tamaño y el tipo de consulta.

28/11/2026

Se elaboró el informe final y se actualizó el README con las instrucciones del programa. Se preparó un guion para grabar el video de demostración.

29/11/2026

Revisión personal del proyecto, pruebas y preparación de la defensa. [Anotar qué revisé, qué aprendí, qué error encontré o corregí y qué decisión puedo explicar.]
29/11/2026

Grabación del video y organización de los archivos para la entrega. 
## Uso de inteligencia artificial

Durante la última entrega continué utilizando ChatGPT como herramienta de apoyo para incorporar Levenshtein, preparar las sugerencias, las pruebas, las mediciones y el informe final. Mi objetivo fue mantener un programa sencillo que pudiera revisar, comprender, modificar y explicar personalmente. Las mediciones iniciales se ejecutaron en el entorno de ChatGPT; las fechas, revisiones personales y grabación se deben completar con información real.
