"""genera datos de prueba y mide el tiempo y la memoria del buscador"""

import csv
import platform
import random
import tracemalloc
from pathlib import Path
from statistics import median
from main import Buscador, cargar_corpus, construir_indice
from estructuras_e2 import Bloom
from datos.generador_corpus import generar, ESCALAS, SEMILLA
from mediciones.benchmark import crear_avl, crear_hash, medir, REPETICIONES

# carpeta donde se guardan los archivos de las mediciones
RUTA = Path(__file__).parent


def ejecutar():
    """crea los datos, compara las búsquedas y guarda los resultados"""
    filas, resumen = [], []
    # prueba dos grupos con varios tamaños y un grupo especial con muchas repeticiones
    for familia, D in [(f, d) for f in ('A', 'B') for d in ESCALAS] + [('C', 128)]:
        ruta = RUTA / f'final_{familia}_{D}.csv'
        # crea el archivo de documentos y prepara las distintas formas de buscarlos
        generar(familia, D, ruta)
        docs = cargar_corpus(ruta)
        indice = construir_indice(docs)
        motor = Buscador()
        motor.reiniciar_corpus(ruta)
        avl, tabla, bloom = motor.avl, motor.tabla, motor.bloom
        diag = tabla.hash_diagnostico()
        vocab = sorted(indice)
        # usa la misma semilla para repetir las mismas palabras en cada ejecución
        rng = random.Random(SEMILLA)
        presentes = rng.choices(vocab, k=100)
        ausentes = [f'ausente{i:06d}' for i in rng.sample(range(1000000), 1000)]
        # comprueba que las formas rápidas den lo mismo que revisar documento por documento
        for q in vocab + ausentes:
            esperado = motor.buscar_lineal(q)
            assert all(motor.buscar(q, m) == esperado for m in ('avl','hash','bloom_hash'))
        # confirma que el árbol, las listas ordenadas y el filtro estén bien preparados
        assert avl.avl_verificar() and motor.verificar_ranking()
        assert all(bloom.bloom_podria_estar(q) for q in vocab)
        # anota grupo, documentos, palabras totales y distintas, y sus documentos
        # también guarda datos de la tabla, la palabra más larga y la semilla usada
        meta = [familia, len(docs), sum(len(t) for _, t in docs), len(indice),
                sum(len(ids) for _, ids in indice.values()), diag['M'], diag['alpha'],
                max(f for f, _ in indice.values()), max(map(len,vocab)), SEMILLA]
        # resume el tamaño de la tabla y los avisos incorrectos del filtro
        resumen.append(meta + [diag['max_cadena'], bloom.m, bloom.k, bloom.tasa_teorica(),
                               len(ausentes), sum(bloom.bloom_podria_estar(q) for q in ausentes)])
        def guardar(fase, metodo, f, qs=None):
            """mide una acción varias veces y guarda sus tiempos"""
            ts = medir(f, qs)
            filas.append(meta + [fase, metodo, len(qs) if qs else 0, *ts,
                                 median(ts), max(ts)-min(ts), 'ns', ''])
        # mide cuánto tarda en leer documentos y preparar cada forma de búsqueda
        for nombre, f in [('carga_tokens', lambda: cargar_corpus(ruta)),
                          ('indice', lambda: construir_indice(docs)),
                          ('avl', lambda: crear_avl(indice)),
                          ('hash', lambda: crear_hash(indice)),
                          ('bloom', lambda: Bloom(indice)),
                          ('bloom_hash', lambda: (crear_hash(indice), Bloom(indice)))]:
            guardar('construccion', nombre, f)
            # mide cuánta memoria extra usa cada forma al prepararse
            tracemalloc.start()
            objeto = f()
            _, pico = tracemalloc.get_traced_memory()
            tracemalloc.stop()
            del objeto
            filas.append(meta + ['memoria', nombre, 0, *(['']*9), 'bytes', pico])
        def bloom_localizar(q):
            # revisa primero el filtro y consulta la tabla solo si la palabra podría estar
            return tabla.localizar(q) if bloom.bloom_podria_estar(q) else []
        for estado, qs in [('presentes', presentes), ('ausentes', ausentes[:100])]:
            # mide búsquedas de palabras presentes y ausentes con cada método
            for nombre, f in [('avl',avl.localizar), ('hash',tabla.localizar), ('bloom_hash',bloom_localizar)]:
                guardar('localizar_'+estado,nombre,f,qs)
                # también mide el tiempo de entregar una copia de la lista encontrada
                guardar('consulta_'+estado,nombre,lambda q: f(q).copy(),qs)
            # mide el tiempo de copiar una lista de documentos ya encontrada
            guardar('materializar_'+estado,'posteo',lambda ids: ids.copy(), [avl.localizar(q) for q in qs])
        # compara los dos métodos que ordenan las palabras más repetidas
        guardar('ranking','counting',lambda: motor.ranking_counting(len(vocab)))
        guardar('ranking','sorted',lambda: motor.ranking_referencia(len(vocab)))
        # cambia una letra de algunas palabras para medir el tiempo de dar sugerencias
        errores = [p + 'x' for p in presentes[:5]]
        guardar('sugerencias','levenshtein',motor.sugerir,errores)
        print(f'{familia} D={len(docs)} V={len(vocab)}: igualdad verificada', flush=True)
    # nombra las columnas comunes de los archivos de resultados
    campos = ['familia','D','P','V','J','M','alpha','Fmax','L','semilla']
    # guarda los tiempos de cada acción y cada repetición
    with (RUTA/'resultados_final.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(campos+['fase','metodo','Q']+[f'rep{i}' for i in range(1,8)]+['mediana','rango','unidad','pico_bytes']); w.writerows(filas)
    # guarda un resumen del tamaño de los datos y del filtro
    with (RUTA/'resumen_final.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(campos+['max_cadena','m','k','p_teorica','ausentes','FP']); w.writerows(resumen)
    # guarda información del equipo y la versión de Python usada
    (RUTA/'entorno_final.txt').write_text(f'Python {platform.python_version()}\n{platform.platform()}\nCPU: {platform.processor() or platform.machine()}\nSemilla: {SEMILLA}\nRepeticiones: {REPETICIONES}\nDispersión: máximo - mínimo. Tiempo ns por operación; memoria pico incremental de tracemalloc en bytes.\n',encoding='utf-8')


if __name__ == '__main__':
    ejecutar()
