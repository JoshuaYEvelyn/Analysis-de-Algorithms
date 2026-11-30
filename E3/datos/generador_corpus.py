import csv
import random
from itertools import product

# estos números hacen que los datos y tamaños se repitan igual
SEMILLA = 2026
ESCALAS = (100, 500, 1000)


def generar(familia, D, ruta):
    """crea un archivo de documentos de prueba según el grupo elegido

    al guardar el archivo, reemplaza cualquier archivo que ya tenga esa ruta
    """
    # usa siempre las mismas elecciones al azar
    rng = random.Random(SEMILLA)
    with open(ruta, 'w', encoding='utf-8', newline='') as archivo:
        w = csv.writer(archivo)
        # cada fila tendrá un ID, un título y un texto
        w.writerow(['doc_id', 'title', 'body'])
        if familia == 'A':
            # usa las mismas 50 palabras en muchos documentos
            vocab = [f'termino{i:04d}' for i in range(50)]
            for i in range(D):
                # cambia el título para incluir todas las palabras y agrega 19 al azar
                w.writerow([f'A{i:05d}', vocab[i % 50],
                            ' '.join(rng.choices(vocab, k=19))])
        elif familia == 'B':
            # crea una palabra nueva para cada documento y la repite en él
            for i in range(D):
                w.writerow([f'B{i:05d}', f'termino{i:04d}', f'termino{i:04d}'])
        elif familia == 'C':
            # las parejas ap y c2 llegan al mismo espacio de la tabla
            claves = [''.join(p) for p in product(['ap', 'c2'], repeat=7)]
            for i, clave in enumerate(claves):
                # crea una palabra distinta y repite eco muchas veces
                w.writerow([f'C{i:05d}', clave, clave + ' ' + 'eco '*100])
        else:
            raise ValueError('Familia inválida.')
