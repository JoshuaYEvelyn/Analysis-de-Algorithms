"""pruebas para revisar las sugerencias de palabras y las mediciones"""

import csv
from pathlib import Path
from levenshtein import levenshtein
from main import REFERENCIA, VERSION
from pruebas.interfaz_evaluacion import cargar, buscar, sugerir, motor
from pruebas.test_e2 import ejecutar_e2, MODOS
from pruebas.test_engine_search import comprobar, rechaza, RESULTADOS, DATOS
from datos.generador_corpus import ESCALAS, SEMILLA, generar
from tempfile import TemporaryDirectory


def ejecutar_e3():
    """ejecuta las pruebas de E3 y devuelve la lista de resultados"""
    # vuelve a correr las pruebas anteriores antes de probar las sugerencias
    ejecutar_e2()
    cargar(REFERENCIA)
    # revisa cuántos cambios separan palabras iguales, distintas y vacías
    comprobar('T12', 'RT21', 'gato/pato, abc/abc, abc/ab, vacío', [1,0,1,3,3],
              [levenshtein(a,b) for a,b in [('gato','pato'),('abc','abc'),('abc','ab'),('','abc'),('abc','')]])
    # una palabra mal escrita debe mostrar la palabra más parecida
    comprobar('T13', 'RT22/23', 'pythom: ausencia exacta y sugerencia', ([], [('python',1)]),
              motor.busqueda_con_sugerencia('pythom'))
    # una palabra correcta debe encontrar sus documentos y no mostrar sugerencias
    comprobar('T20', 'RT22/23', 'PYTHON: resultado exacto sin sugerencias', (['D01'], []),
              motor.busqueda_con_sugerencia('PYTHON'))
    # crea un archivo pequeño para probar sugerencias y empates
    with TemporaryDirectory() as tmp:
        ruta = Path(tmp)/'empates.csv'
        ruta.write_text('doc_id,title,body\nX1,gato,pato dato rato gata gasa pata cosmos\n', encoding='utf-8')
        cargar(ruta)
        # revisa el orden cuando varias palabras están igual de cerca
        comprobar('T20', 'RT22', 'bato: empates y límite 2', [('dato',1),('gato',1),('pato',1),('rato',1),('gata',2),('pata',2)], sugerir('bato'))
        # al permitir menos cambios, deben quedar menos sugerencias
        comprobar('T20', 'RT22', 'distancia 1 y 0', [[('dato',1),('gato',1),('pato',1),('rato',1)], []], [sugerir('bato',1), sugerir('bato',0)])
        # comprueba que las consultas vacías y los límites incorrectos se rechacen
        comprobar('T20', 'RT22', 'entradas inválidas', True, all(rechaza(f) for f in [lambda: sugerir(''),lambda: sugerir('dos palabras'),lambda: sugerir('bato',3),lambda: sugerir('bato',-1)]))
    # vuelve a los documentos de ejemplo para las siguientes pruebas
    cargar(REFERENCIA)
    # pedir sugerencias no debe cambiar los resultados de las búsquedas normales
    comprobar('T21', 'RT23', 'sugerencia no modifica búsqueda', [[],[],[],[]], [buscar('pythom',m) for m in MODOS])
    carpeta = REFERENCIA.parent.parent/'mediciones'
    # abre los archivos con el resumen y los resultados de las mediciones
    with (carpeta/'resumen_final.csv').open(encoding='utf-8') as f:
        resumen = list(csv.DictReader(f))
    with (carpeta/'resultados_final.csv').open(encoding='utf-8') as f:
        filas = list(csv.DictReader(f))
    # cada grupo debe tener las escalas previstas y usar la misma semilla
    for familia in ['A','B']:
        subset = [r for r in resumen if r['familia']==familia]
        comprobar('T22', 'Benchmark', f'familia {familia}: escalas y semilla', True,
                  [int(r['D']) for r in subset]==list(ESCALAS) and all(int(r['semilla'])==SEMILLA for r in subset))
    # comprueba las condiciones especiales de tamaño y cantidad de palabras de cada grupo
    comprobar('T22','Benchmark','A: V fijo; B: J=V; C: colisiones y frecuencia extrema',True,
              len({r['V'] for r in resumen if r['familia']=='A'})==1 and all(r['J']==r['V'] for r in resumen if r['familia']=='B') and any(int(r['max_cadena'])>=128 and int(r['Fmax'])>=10000 for r in resumen if r['familia']=='C'))
    # revisa que haya siete repeticiones y que los números tengan la unidad correcta
    comprobar('T22','Benchmark','7 repeticiones, unidades y memoria separada',True,
              len(resumen)==7 and len(filas)==203 and all((r['unidad']=='bytes' and r['pico_bytes']) or (r['unidad']=='ns' and all(float(r[f'rep{i}'])>=0 for i in range(1,8))) for r in filas))
    # genera el mismo archivo dos veces y comprueba que ambos sean iguales
    with TemporaryDirectory() as tmp:
        p=Path(tmp)/'a.csv'; generar('A',100,p)
        comprobar('T22','Benchmark','generación reproducible',True,p.read_bytes()==(carpeta/'final_A_100.csv').read_bytes())
    # comprueba que las pruebas hayan cubierto los 22 casos requeridos
    comprobar('T22','Benchmark','22 identificadores de aceptación',True, set(range(1,23)) <= {int(t[1:]) for r in RESULTADOS for t in r[0].split('/')})
    # guarda una tabla con las pruebas, lo esperado y lo que se obtuvo
    with (REFERENCIA.parent.parent/'pruebas'/'trazabilidad_final.csv').open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f); w.writerow(['version','caso','requisito','entrada','esperado','obtenido','estado','analisis'])
        # agrega una fila por cada prueba
        for r in RESULTADOS: w.writerow([VERSION,*r,'Coincide con el esperado.'])
    print(f'Total final: {len(RESULTADOS)} comprobaciones correctas.')
    return RESULTADOS


if __name__ == '__main__':
    ejecutar_e3()
