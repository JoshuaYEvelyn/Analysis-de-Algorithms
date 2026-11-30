import random
from main import REFERENCIA
from estructuras_e2 import TablaHash
from pruebas.interfaz_evaluacion import cargar, buscar, ranking, motor
from pruebas.test_engine_search import comprobar, rechaza, ejecutar, RESULTADOS, DATOS

# formas de búsqueda que se comparan en las pruebas
MODOS = ['lineal', 'avl', 'hash', 'bloom_hash']
# usar siempre los mismos números hace que la prueba se repita igual
SEMILLA = 2026


def ejecutar_e2():
    """prueba que la tabla, el filtro y las listas de palabras funcionen bien"""
    ejecutar()  # vuelve a correr las pruebas anteriores para asegurar que siguen bien
    cargar(REFERENCIA)
    # estas dos palabras llegan al mismo espacio de la tabla
    tabla = TablaHash(4)
    tabla.hash_insertar('a', ['D01'])
    tabla.hash_insertar('e', ['D02'])
    # comprueba que las dos palabras se puedan recuperar aunque compartan espacio
    comprobar('T09', 'RT10/11', 'a,e: mismo cubo y recuperación',
              [True, ['D01'], ['D02'], 2],
              [tabla.posicion('a') == tabla.posicion('e'), tabla.hash_buscar('a'),
               tabla.hash_buscar('e'), tabla.hash_diagnostico()['max_cadena']])
    # revisa que el filtro no descarte palabras que sí existen
    comprobar('T10', 'RT14/15/16', 'todos los términos pasan Bloom',
              True, all(motor.bloom.bloom_podria_estar(p) for p in motor.indice))
    # comprueba el orden de las palabras que más se repiten, incluso si hay empates
    comprobar('T11', 'RT18/19', 'empates en ranking',
              [('palabras', 4), ('busca', 3), ('datos', 3)], ranking(3))
    tabla.hash_insertar('i', ['D03'])
    tabla.hash_insertar('m', ['D04'])  # al llenarse, la tabla crea más espacios
    tabla.hash_insertar('a', ['D05'])  # cambia los datos de a sin guardarla dos veces
    # comprueba que la tabla pueda crecer, actualizar y seguir encontrando palabras
    comprobar('T17', 'RT10/12/13', 'rehash, actualización y recuperación',
              [{'M': 8, 'V': 4, 'alpha': 0.5, 'ocupados': 2, 'max_cadena': 2},
               [['D05'], ['D02'], ['D03'], ['D04']]],
              [tabla.hash_diagnostico(), [tabla.hash_buscar(p) for p in ['a','e','i','m']]])
    # crea una lista repetible de palabras que no aparecen en los documentos
    rng = random.Random(SEMILLA)
    ausentes = [f'ausente{x}' for x in rng.sample(range(1000000), 1000)]
    # confirma que ninguna de esas palabras está realmente en el corpus
    assert all(buscar(p, 'lineal') == [] for p in ausentes)
    bloom = motor.bloom
    # el filtro puede confundir algunas palabras ausentes con palabras presentes
    positivos = [p for p in ausentes if bloom.bloom_podria_estar(p)]
    tasa = bloom.bloom_evaluar(ausentes)
    # comprueba el tamaño del filtro y que el cálculo de confusiones coincida
    comprobar('T18', 'RT14/17', 'muestra 1000 ausentes, semilla 2026',
              [True, True, True], [bloom.n == len(motor.indice),
               len(bloom.bits) == (bloom.m+7)//8, tasa == len(positivos)/1000])
    # muestra los datos del filtro y una palabra que pudo confundir
    print('Bloom:', bloom.n, bloom.m, bloom.k, 'teórica', bloom.tasa_teorica(),
          'FP', len(positivos), 'tasa', tasa, 'ejemplo', positivos[:1])
    # revisa los rankings y que se rechacen cantidades incorrectas
    comprobar('T19', 'RT18/19/20', 'ranking completo, k>V y k inválido',
              [True, True, True, True, True],
              [motor.verificar_ranking(), ranking(1000) == motor.ranking_referencia(1000),
               rechaza(lambda: ranking(0)), rechaza(lambda: ranking(-1)),
               rechaza(lambda: ranking(1.5))])
    for ruta in [REFERENCIA, DATOS / 'corpus_adicional.csv']:
        # repite las pruebas usando dos listas distintas de documentos
        cargar(ruta)
        # compara cada forma de buscar con la búsqueda que revisa documento por documento
        consultas = list(motor.indice) + ausentes
        comprobar('T21', 'RT04/07/11/16', ruta.name + ': todo V y 1000 ausentes',
                  True, all(all(buscar(p, m) == buscar(p, 'lineal') for m in MODOS)
                            for p in consultas))
        # todas las palabras existentes deben pasar el filtro
        comprobar('T10', 'RT15/16', ruta.name + ': sin falsos negativos',
                  True, all(motor.bloom.bloom_podria_estar(p) for p in motor.indice))
        # guarda el estado para comprobar que un archivo inválido no lo cambie
        anterior = motor.documentos, motor.indice, motor.avl, motor.tabla, motor.bloom
        for archivo in ['invalido_duplicado.csv', 'invalido_corrupto.csv',
                        'invalido_vacio.csv', 'invalido_sin_tokens.csv']:
            # después del error, las mismas estructuras deben seguir en uso
            comprobar('T07/T15', 'RT05', archivo + ': estado completo intacto', True,
                      rechaza(lambda: cargar(DATOS / archivo)) and
                      all(a is b for a, b in zip(anterior, (motor.documentos, motor.indice,
                                                           motor.avl, motor.tabla, motor.bloom))))
    # al cargar otro corpus, las palabras exclusivas del anterior deben desaparecer
    comprobar('T14', 'RT05', 'otro corpus no conserva python', [[]]*4,
              [buscar('python', m) for m in MODOS])
    # las consultas vacías, con varias palabras o solo signos deben rechazarse
    comprobar('T16', 'RT01/02', 'consultas inválidas en los 4 modos', True,
              all(rechaza(lambda: buscar(p, m)) for m in MODOS for p in ['', 'dos palabras', '!!!']))
    # deja cargado el archivo de ejemplo al terminar
    cargar(REFERENCIA)
    print(f'Total: {len(RESULTADOS)} comprobaciones correctas.')
    return RESULTADOS


if __name__ == '__main__':
    ejecutar_e2()
