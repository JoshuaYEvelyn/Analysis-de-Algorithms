"""mide cuánto tardan varias formas de preparar y buscar palabras"""

import csv
import random
import platform
from pathlib import Path
from statistics import median
from time import perf_counter_ns
from main import cargar_corpus, construir_indice, AVL, Buscador
from estructuras_e2 import TablaHash, Bloom

# carpeta donde se guardan los archivos de prueba y los resultados
RUTA = Path(__file__).parent
# número que permite repetir las mismas palabras al azar
SEMILLA = 2026
# cantidad de veces que se repite cada medición
REPETICIONES = 7


def generar(D, ruta):
    """crea un archivo de prueba con la cantidad de documentos indicada"""
    # usa siempre las mismas 50 palabras para poder comparar los tamaños
    rng = random.Random(SEMILLA)
    vocab = [f'termino{i:02d}' for i in range(50)]
    with ruta.open('w', encoding='utf-8', newline='') as archivo:
        w = csv.writer(archivo)
        # escribe los nombres de las columnas del archivo
        w.writerow(['doc_id', 'title', 'body'])
        for i in range(D):
            # cambia la palabra del título en cada documento para incluir las 50
            # agrega también 19 palabras elegidas al azar en el texto
            w.writerow([f'G{i:05d}', vocab[i % 50],
                        ' '.join(rng.choices(vocab, k=19))])
    return vocab


def crear_avl(indice):
    """guarda cada palabra y sus documentos en un árbol"""
    arbol = AVL()
    for clave, (_, ids) in indice.items():
        arbol.avl_insertar(clave, ids)
    return arbol


def crear_hash(indice):
    """guarda cada palabra y sus documentos en una tabla"""
    tabla = TablaHash()
    for clave, (_, ids) in indice.items():
        tabla.hash_insertar(clave, ids)
    return tabla


def medir(funcion, consultas=None):
    """mide una acción varias veces y devuelve sus tiempos por consulta

    hace una prueba inicial para preparar el programa, pero no la cuenta
    """
    # esta primera vuelta prepara la acción y queda fuera de los tiempos
    if consultas is None:
        funcion()
    else:
        for q in consultas:
            funcion(q)
    tiempos = []
    # mide varias vueltas y calcula el tiempo medio de cada consulta
    for _ in range(REPETICIONES):
        inicio = perf_counter_ns()
        if consultas is None:
            funcion()
        else:
            for q in consultas:
                funcion(q)
        tiempos.append((perf_counter_ns() - inicio) / (len(consultas) if consultas else 1))
    return tiempos


def ejecutar():
    """crea los archivos de prueba, mide las búsquedas y guarda los resultados"""
    filas = []
    # muestra qué versión de Python y qué equipo se usan
    print(platform.python_version(), platform.platform(), 'semilla', SEMILLA)
    # compara un grupo de 100 documentos con otro de 1000
    for D in [100, 1000]:
        ruta = RUTA / f'corpus_A_{D}.csv'
        # crea y lee los documentos, y prepara una guía de sus palabras
        vocab = generar(D, ruta)
        docs = cargar_corpus(ruta)
        indice = construir_indice(docs)
        # prepara el árbol, la tabla, el filtro y el buscador
        avl, tabla, bloom = crear_avl(indice), crear_hash(indice), Bloom(indice)
        motor = Buscador()
        motor.reiniciar_corpus(ruta)
        # prepara muchas consultas de palabras que sí están y que no están
        presentes = vocab * 10
        ausentes = [f'ausente{i:02d}' for i in range(50)] * 10
        # comprueba que las formas rápidas den lo mismo que revisar documentos uno por uno
        for q in vocab + ausentes[:50]:
            assert all(motor.buscar(q, m) == motor.buscar(q, 'lineal')
                       for m in ['avl', 'hash', 'bloom_hash'])
        def bloom_localizar(q):
            # consulta la tabla solo si el filtro dice que la palabra podría estar
            return tabla.localizar(q) if bloom.bloom_podria_estar(q) else []
        # guarda datos del tamaño de los documentos y de la tabla
        meta = [D, sum(len(t) for _, t in docs), len(indice),
                sum(len(ids) for _, ids in indice.values()),
                len(tabla.cubos), tabla.V / len(tabla.cubos), SEMILLA]
        def guardar(fase, metodo, consultas, tiempos):
            """guarda los datos de una medición junto con sus tiempos"""
            filas.append(meta + [fase, metodo, consultas, *tiempos,
                                 median(tiempos), max(tiempos)-min(tiempos)])
        # mide cuánto tarda en leer los documentos y preparar cada forma de buscar
        for nombre, f in [('carga_tokens', lambda: cargar_corpus(ruta)),
                          ('indice', lambda: construir_indice(docs)),
                          ('avl', lambda: crear_avl(indice)),
                          ('hash', lambda: crear_hash(indice)),
                          ('bloom', lambda: Bloom(indice))]:
            guardar('construccion', nombre, 0, medir(f))
        # mide búsquedas de palabras presentes y ausentes
        for estado, qs in [('presentes', presentes), ('ausentes', ausentes)]:
            for nombre, f in [('avl', avl.localizar), ('hash', tabla.localizar),
                              ('bloom_hash', bloom_localizar)]:
                # mide el tiempo de encontrar los documentos
                guardar('localizar_' + estado, nombre, len(qs), medir(f, qs))
                # también mide el tiempo de devolver una copia de la lista encontrada
                guardar('consulta_' + estado, nombre, len(qs),
                        medir(lambda q: f(q).copy(), qs))
    # crea un archivo con las cantidades, los métodos y los tiempos medidos
    with (RUTA / 'resultados.csv').open('w', encoding='utf-8', newline='') as archivo:
        w = csv.writer(archivo)
        w.writerow(['D','P','V','J','M','alpha','semilla','fase','metodo','Q',
                    *[f'rep{i}_ns' for i in range(1, 8)], 'mediana_ns','rango_ns'])
        w.writerows(filas)
    # confirma que las búsquedas coincidieron y que se guardó el archivo
    print('Igualdad con lineal verificada en ambas escalas; resultados.csv guardado.')


if __name__ == '__main__':
    ejecutar()
