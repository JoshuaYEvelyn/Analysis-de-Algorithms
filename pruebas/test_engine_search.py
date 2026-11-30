"""Pruebas E1. Ejecutar: python -m pruebas.test_engine_search"""
from main import AVL, REFERENCIA, VERSION, tokenizar, normalizar
from pruebas.interfaz_evaluacion import cargar, buscar, motor

DATOS = REFERENCIA.parent
RESULTADOS = []


def comprobar(caso, rt, entrada, esperado, obtenido):
    assert obtenido == esperado, (caso, esperado, obtenido)
    RESULTADOS.append((caso, rt, entrada, str(esperado), str(obtenido), 'OK'))
    print(f'{caso} | {rt} | {entrada} | {obtenido} | OK')


def ambos(palabra):
    return [buscar(palabra, 'lineal'), buscar(palabra, 'avl')]


def rechaza(funcion):
    try:
        funcion()
    except ValueError as error:
        return bool(str(error))
    return False


def ejecutar():
    RESULTADOS.clear()
    print('Versión:', VERSION)
    cargar(REFERENCIA)
    comprobar('T01', 'RT03', '6 documentos',
              ['D01', 'D02', 'D03', 'D04', 'D05', 'D06'],
              [id_doc for id_doc, _ in motor.documentos])
    ids = ['D01', 'D02', 'D03']
    comprobar('T02', 'RT03/04/07', 'busca (lineal, AVL)', [ids, ids], ambos('busca'))
    for caso, palabra, ids, frecuencia in [
        ('T03', 'palabras', ['D02', 'D03', 'D05', 'D06'], 4),
        ('T04', 'python', ['D01'], 2),
    ]:
        comprobar(caso, 'RT02/03', palabra + ' (2 modos y frecuencia)',
                  [[ids, ids], (frecuencia, ids)],
                  [ambos(palabra), motor.indice[palabra]])
    comprobar('T05', 'RT04/07', 'inexistente', [[], []], ambos('inexistente'))
    comprobar('T06', 'RT01/02', 'PYTHON, NFKC, acentos, guion bajo',
              [[['D01'], ['D01']], 'full', ['canción', 'cancion', 'uno', 'dos', '123']],
              [ambos('PYTHON'), normalizar('ＦＵＬＬ'), tokenizar('Canción cancion uno_dos 123')])
    for archivo in ['invalido_duplicado.csv', 'invalido_corrupto.csv']:
        anterior = motor.documentos, motor.indice, motor.avl
        rechazo = rechaza(lambda: cargar(DATOS / archivo))
        intacto = all(a is b for a, b in zip(anterior, (motor.documentos, motor.indice, motor.avl)))
        comprobar('T07', 'RT05', archivo + ': rechazo y estado intacto',
                  [True, True, [['D01'], ['D01']]], [rechazo, intacto, ambos('python')])
    for caso, claves in [('LL', ['30', '20', '10']), ('RR', ['10', '20', '30']),
                         ('LR', ['30', '10', '20']), ('RL', ['10', '30', '20'])]:
        arbol = AVL()
        estados = []
        for clave in claves:
            arbol.avl_insertar(clave, ['A01'])
            estados.append(arbol.avl_verificar())
        arbol.avl_insertar('20', ['A02'])
        comprobar('T08', 'RT06/08/09', caso + ': raíz, orden, balance, actualización',
                  ['20', ['10', '20', '30'], [True]*3, True, ['A02']],
                  [arbol.raiz.clave, arbol.avl_inorder(), estados,
                   arbol.avl_verificar(), arbol.avl_buscar('20')])
    # Contraste de todo el vocabulario (no solo tres palabras).
    comprobar('T08', 'RT07/08/09', 'AVL del corpus: orden y coincidencia total',
              [True, True, True],
              [motor.avl.avl_verificar(), motor.avl.avl_inorder() == sorted(motor.indice),
               all(buscar(p, 'avl') == buscar(p, 'lineal') for p in motor.indice)])
    cargar(DATOS / 'corpus_adicional.csv')
    comprobar('T14', 'RT05', 'reiniciar: eco, python, IDs, acentos',
              [[['A01', 'A02']]*2, [[], []], ['A01', 'A02', 'A03'],
               [['A01']]*2, [['A02']]*2, (3, ['A01', 'A02']), True],
              [ambos('eco'), ambos('python'), [d[0] for d in motor.documentos],
               ambos('canción'), ambos('cancion'), motor.indice['eco'],
               motor.avl.avl_inorder() == sorted(motor.indice)])
    for archivo in ['invalido_vacio.csv', 'invalido_sin_tokens.csv']:
        comprobar('T15', 'RT05', archivo + ': rechazo y conservación',
                  [True, [['A01', 'A02']]*2],
                  [rechaza(lambda: cargar(DATOS / archivo)), ambos('eco')])
    for palabra in ['', 'dos palabras', '!!!', 'uno_dos']:
        comprobar('T16', 'RT01/02', repr(palabra) + ': ambos rechazan',
                  [True, True], [rechaza(lambda: buscar(palabra, m)) for m in ['lineal', 'avl']])
    comprobar('T16', 'RT01/02', 'consulta con puntuación (un token)',
              [['A01', 'A02']]*2, ambos(' eco! '))
    cargar(REFERENCIA)
    print(f'{len(RESULTADOS)} comprobaciones correctas; 11 casos de aceptación cubiertos.')
    return RESULTADOS


if __name__ == '__main__':
    ejecutar()
