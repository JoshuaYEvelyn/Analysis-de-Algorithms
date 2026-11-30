# Bitácora de contribuciones — E2

Equipo: 4  
Integrante 1: Jochua Miguel Sanchez Leana M045405

## Registro de actividades

24/11/2026
Hoy toca revisar los documentos para la segunda entrega del proyecto. En esta ocasión tendremos que incorporar una tabla hash, un filtro Bloom y el algoritmo de ordenamiento Counting Sort.

Seguiré utilizando la misma idea de la primera entrega, procurando que el programa sea lo más simple y sencillo posible, pero que cumpla con todo lo que se pide.

24/11/2026

Se utilizará el código de la primera entrega como base para continuar con el proyecto, evitando volver a desarrollar las funciones que ya tenemos.

24/11/2026

Con apoyo de ChatGPT se comenzó a desarrollar la tabla hash para almacenar y buscar las palabras del índice invertido.

Se utilizará el método de encadenamiento para solucionar las colisiones, ya que es una forma sencilla de almacenar varias palabras en una misma posición.

24/11/2026

Se incorporó una función para calcular el factor de carga de la tabla hash y otra para aumentar su tamaño cuando sea necesario, evitando que se pierdan las palabras almacenadas.

24/11/2026

El día de hoy incorporaremos el filtro Bloom. Su objetivo será identificar rápidamente si una palabra no existe o si posiblemente se encuentra dentro del corpus.

En caso de que posiblemente exista, se realizará una búsqueda en la tabla hash para comprobarlo.

24/11/2026

Se prepararon las pruebas del filtro Bloom para comprobar que reconoce las palabras almacenadas y calcular cuántos falsos positivos puede generar al buscar palabras inexistentes.

25/11/2026

Se incorporó el algoritmo Counting Sort para ordenar las palabras de mayor a menor frecuencia. En caso de que dos palabras tengan la misma frecuencia, deberán aparecer en orden alfabético.

Para esto se aprovechará el recorrido ordenado del árbol AVL que desarrollamos en la primera entrega.

25/11/2026

Se actualizaron las opciones del programa principal para poder realizar búsquedas utilizando los diferentes métodos, consultar el ranking de palabras y observar información de la tabla hash y del filtro Bloom.

25/11/2026

Con ayuda de ChatGPT se prepararon las pruebas correspondientes a la segunda entrega. También se conservaron las pruebas de E1 para comprobar que las nuevas funciones no afecten el funcionamiento anterior del programa.

25/11/2026

Se prepararon dos corpus de diferentes tamaños, uno de 100 documentos y otro de 1000 documentos, para realizar una comparación del rendimiento de las estructuras de búsqueda.

La idea es observar cómo se comportan el árbol AVL, la tabla hash y el filtro Bloom al trabajar con diferentes cantidades de información.

26/11/2026

Se elaborará el informe de evidencias de E2, incluyendo el funcionamiento de los nuevos algoritmos, las pruebas, el análisis de complejidad y los resultados de las comparaciones realizadas.

26/11/2026

Con ayuda de ChatGPT se actualizará el README para incluir las nuevas funciones del programa y las instrucciones para ejecutar las pruebas y las mediciones.

26/11/2026

Revisión final del proyecto, comprobación de las funciones anteriores y nuevas, y organización de los archivos necesarios para la segunda entrega.

## Uso de inteligencia artificial

Durante el desarrollo de esta segunda entrega continué utilizando ChatGPT como herramienta de apoyo para incorporar las nuevas estructuras y algoritmos, simplificar el código, preparar las pruebas, realizar las comparaciones de rendimiento y elaborar la documentación.

Al igual que en la primera entrega, mi objetivo fue obtener un programa que cumpliera con los requisitos del proyecto sin complicarlo innecesariamente, para poder comprender su funcionamiento, modificarlo y explicarlo personalmente.