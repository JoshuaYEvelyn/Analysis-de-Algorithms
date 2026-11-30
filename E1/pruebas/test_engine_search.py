"""pruebas para revisar la búsqueda de palabras y el árbol"""
from main import AVL, REFERENCIA, VERSION, tokenizar, normalizar
from pruebas.interfaz_evaluacion import cargar, buscar, motor

# carpeta donde están los archivos de prueba
DATOS = REFERENCIA.parent
# lista donde se van guardando los resultados de las pruebas
RESULTADOS = []


def comprobar(caso, rt, entrada, esperado, obtenido):
    """compara el resultado real con el que se esperaba y lo muestra"""
    # si los resultados no coinciden, detiene la prueba y muestra el problema
    assert obtenido == esperado, (caso, esperado, obtenido)
    RESULTADOS.append((caso, rt, entrada, str(esperado), str(obtenido), 'OK'))
    print(f'{caso} | {rt} | {entrada} | {obtenido} | OK')


def ambos(palabra):
    """busca una palabra revisando documentos y usando el árbol"""
    return [buscar(palabra, 'lineal'), buscar(palabra, 'avl')]


def rechaza(funcion):
    """devuelve sí si la acción falla como se esperaba"""
    try:
        funcion()
    except ValueError as error:
        return bool(str(error))
    return False


def ejecutar():
    """corre las pruebas principales y devuelve todos sus resultados"""
    # empieza una lista nueva para no mezclar resultados anteriores
    RESULTADOS.clear()
    print('Versión:', VERSION)
    # carga los documentos de ejemplo antes de probar las búsquedas
    cargar(REFERENCIA)
    # comprueba que estén cargados los seis documentos esperados
    comprobar('T01', 'RT03', '6 documentos',
              ['D01', 'D02', 'D03', 'D04', 'D05', 'D06'],
              [id_doc for id_doc, _ in motor.documentos])
    ids = ['D01', 'D02', 'D03']
    # comprueba que las dos formas de buscar encuentren los mismos documentos
    comprobar('T02', 'RT03/04/07', 'busca (lineal, AVL)', [ids, ids], ambos('busca'))
    # comprueba las palabras que aparecen en varios documentos y su cantidad
    for caso, palabra, ids, frecuencia in [
        ('T03', 'palabras', ['D02', 'D03', 'D05', 'D06'], 4),
        ('T04', 'python', ['D01'], 2),
    ]:
        comprobar(caso, 'RT02/03', palabra + ' (2 modos y frecuencia)',
                  [[ids, ids], (frecuencia, ids)],
                  [ambos(palabra), motor.indice[palabra]])
    # una palabra que no existe debe devolver una lista vacía
    comprobar('T05', 'RT04/07', 'inexistente', [[], []], ambos('inexistente'))
    # comprueba que se ignoren mayúsculas y signos y que se lean bien letras especiales
    comprobar('T06', 'RT01/02', 'PYTHON, NFKC, acentos, guion bajo',
              [[['D01'], ['D01']], 'full', ['canción', 'cancion', 'uno', 'dos', '123']],
              [ambos('PYTHON'), normalizar('ＦＵＬＬ'), tokenizar('Canción cancion uno_dos 123')])
    for archivo in ['invalido_duplicado.csv', 'invalido_corrupto.csv']:
        # guarda el estado antes de intentar cargar un archivo con problemas
        anterior = motor.documentos, motor.indice, motor.avl
        rechazo = rechaza(lambda: cargar(DATOS / archivo))
        # comprueba que el error no haya reemplazado los documentos actuales
        intacto = all(a is b for a, b in zip(anterior, (motor.documentos, motor.indice, motor.avl)))
        comprobar('T07', 'RT05', archivo + ': rechazo y estado intacto',
                  [True, True, [['D01'], ['D01']]], [rechazo, intacto, ambos('python')])
    # prueba cuatro formas de insertar palabras que podrían inclinar el árbol
    for caso, claves in [('LL', ['30', '20', '10']), ('RR', ['10', '20', '30']),
                         ('LR', ['30', '10', '20']), ('RL', ['10', '30', '20'])]:
        arbol = AVL()
        estados = []
        for clave in claves:
            arbol.avl_insertar(clave, ['A01'])
            # revisa que el árbol siga acomodado después de cada palabra
            estados.append(arbol.avl_verificar())
        # vuelve a insertar una palabra para comprobar que se actualice
        arbol.avl_insertar('20', ['A02'])
        comprobar('T08', 'RT06/08/09', caso + ': raíz, orden, balance, actualización',
                  ['20', ['10', '20', '30'], [True]*3, True, ['A02']],
                  [arbol.raiz.clave, arbol.avl_inorder(), estados,
                   arbol.avl_verificar(), arbol.avl_buscar('20')])
    # revisa todas las palabras y compara el árbol con la búsqueda sencilla
    comprobar('T08', 'RT07/08/09', 'AVL del corpus: orden y coincidencia total',
              [True, True, True],
              [motor.avl.avl_verificar(), motor.avl.avl_inorder() == sorted(motor.indice),
               all(buscar(p, 'avl') == buscar(p, 'lineal') for p in motor.indice)])
    # carga otro grupo de documentos para comprobar que el buscador se actualice
    cargar(DATOS / 'corpus_adicional.csv')
    comprobar('T14', 'RT05', 'reiniciar: eco, python, IDs, acentos',
              [[['A01', 'A02']]*2, [[], []], ['A01', 'A02', 'A03'],
               [['A01']]*2, [['A02']]*2, (3, ['A01', 'A02']), True],
              [ambos('eco'), ambos('python'), [d[0] for d in motor.documentos],
               ambos('canción'), ambos('cancion'), motor.indice['eco'],
               motor.avl.avl_inorder() == sorted(motor.indice)])
    for archivo in ['invalido_vacio.csv', 'invalido_sin_tokens.csv']:
        # los archivos vacíos o sin palabras deben rechazarse sin perder datos
        comprobar('T15', 'RT05', archivo + ': rechazo y conservación',
                  [True, [['A01', 'A02']]*2],
                  [rechaza(lambda: cargar(DATOS / archivo)), ambos('eco')])
    # consultas vacías, con varias palabras o solo signos deben rechazarse
    for palabra in ['', 'dos palabras', '!!!', 'uno_dos']:
        comprobar('T16', 'RT01/02', repr(palabra) + ': ambos rechazan',
                  [True, True], [rechaza(lambda: buscar(palabra, m)) for m in ['lineal', 'avl']])
    comprobar('T16', 'RT01/02', 'consulta con puntuación (un token)',
              [['A01', 'A02']]*2, ambos(' eco! '))
    # deja cargados los documentos de ejemplo y muestra cuántas pruebas pasaron
    cargar(REFERENCIA)
    print(f'{len(RESULTADOS)} comprobaciones correctas; 11 casos de aceptación cubiertos.')
    return RESULTADOS


if __name__ == '__main__':
    ejecutar()
