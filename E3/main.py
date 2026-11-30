"""buscador de palabras que encuentra documentos y ofrece otras palabras parecidas"""

import csv
import re
import unicodedata
from pathlib import Path

from estructuras_e2 import TablaHash, Bloom, ranking_counting, ranking_referencia

from levenshtein import levenshtein

# guarda la versión del programa y la dirección del archivo de ejemplo
VERSION = 'E3-v1.0'
REFERENCIA = Path(__file__).parent / 'datos' / 'documentos_referencia.csv'


# preparar el texto y leer la lista de documentos
def normalizar(texto):
    """pone las letras en una forma común y las pasa a minúsculas"""
    return unicodedata.normalize('NFKC', texto).casefold()


def tokenizar(texto):
    """separa el texto en palabras y números, e ignora signos como comas"""
    return re.findall(r'[^\W_]+', normalizar(texto))


def validar_consulta(termino):
    """revisa que lo escrito sea texto con una sola palabra"""
    if not isinstance(termino, str):
        raise ValueError('La consulta debe ser texto.')
    tokens = tokenizar(termino)
    if len(tokens) != 1:
        raise ValueError('Escribe una sola palabra.')
    return tokens[0]


def cargar_corpus(ruta):
    """lee los documentos de un archivo y guarda cada ID junto con sus palabras

    revisa que el archivo tenga las columnas esperadas, IDs distintos y al menos
    una palabra para buscar
    """
    documentos = []
    ids = set()
    try:
        with open(ruta, encoding='utf-8', newline='') as archivo:
            lector = csv.reader(archivo, strict=True)
            if next(lector, None) != ['doc_id', 'title', 'body']:
                raise ValueError('Encabezados requeridos: doc_id,title,body.')
            for fila in lector:
                if len(fila) != 3:
                    raise ValueError(f'Fila {lector.line_num}: se requieren 3 campos.')
                id_doc, titulo, cuerpo = fila
                id_doc = id_doc.strip()
                if not id_doc or not titulo.strip():
                    raise ValueError(f'Fila {lector.line_num}: ID o título vacío.')
                if id_doc in ids:
                    raise ValueError(f'ID repetido: {id_doc}.')
                ids.add(id_doc)
                documentos.append((id_doc, tokenizar(titulo + ' ' + cuerpo)))
    except (OSError, UnicodeError, csv.Error) as error:
        raise ValueError(f'CSV inválido: {error}') from error
    if not documentos or not any(tokens for _, tokens in documentos):
        raise ValueError('Corpus vacío o sin tokens.')
    return sorted(documentos)


# hacer una guía para saber en qué documentos aparece cada palabra
def construir_indice(documentos):
    """guarda cada palabra, cuántas veces aparece y en qué documentos está"""
    indice = {}
    # los documentos ya están ordenados por su ID
    for id_doc, tokens in documentos:
        for palabra in tokens:
            frecuencia, ids = indice.get(palabra, (0, []))
            if not ids or ids[-1] != id_doc:
                ids.append(id_doc)
            indice[palabra] = (frecuencia + 1, ids)
    return indice


# guardar las palabras en cajitas conectadas para encontrarlas rápido
class Nodo:
    """cada cajita guarda una palabra, sus documentos y sus dos ramas"""

    def __init__(self, clave, posteo):
        self.clave = clave
        self.posteo = posteo.copy()
        self.altura = 0
        self.izq = None
        self.der = None


def altura(nodo):
    """cuenta los niveles de esta rama; una rama vacía vale menos uno"""
    if nodo is None:
        return -1
    return nodo.altura


def actualizar(nodo):
    """actualiza cuántos niveles tiene esta cajita y sus ramas"""
    nodo.altura = 1 + max(altura(nodo.izq), altura(nodo.der))


def balance(nodo):
    """compara la altura de la rama izquierda con la de la derecha"""
    return altura(nodo.izq) - altura(nodo.der)


def rotar_derecha(nodo):
    """cambia de lugar las cajitas para enderezar una rama inclinada a la izquierda"""
    nueva = nodo.izq
    nodo.izq = nueva.der
    nueva.der = nodo
    actualizar(nodo)
    actualizar(nueva)
    return nueva


def rotar_izquierda(nodo):
    """cambia de lugar las cajitas para enderezar una rama inclinada a la derecha"""
    nueva = nodo.der
    nodo.der = nueva.izq
    nueva.izq = nodo
    actualizar(nodo)
    actualizar(nueva)
    return nueva


def insertar(nodo, clave, posteo):
    """coloca una palabra o actualiza los documentos si ya estaba"""
    if nodo is None:
        return Nodo(clave, posteo)
    if clave < nodo.clave:
        nodo.izq = insertar(nodo.izq, clave, posteo)
    elif clave > nodo.clave:
        nodo.der = insertar(nodo.der, clave, posteo)
    else:
        nodo.posteo = posteo.copy()  # cambia sus documentos sin crear otra cajita
        return nodo

    actualizar(nodo)
    # si un lado queda mucho más alto, mueve cajitas para recuperar el equilibrio
    if balance(nodo) > 1:
        if balance(nodo.izq) < 0:  # primero acomoda la rama izquierda
            nodo.izq = rotar_izquierda(nodo.izq)
        return rotar_derecha(nodo)  # termina de enderezar el lado izquierdo
    if balance(nodo) < -1:
        if balance(nodo.der) > 0:  # primero acomoda la rama derecha
            nodo.der = rotar_derecha(nodo.der)
        return rotar_izquierda(nodo)  # termina de enderezar el lado derecho
    return nodo


class AVL:
    """arbol de palabras que se acomoda para que buscar no sea lento"""

    def __init__(self):
        self.raiz = None

    def avl_insertar(self, clave, posteo):
        """agrega una palabra y los documentos donde aparece"""
        # la lista de documentos debe estar ordenada y no repetir IDs
        self.raiz = insertar(self.raiz, clave, posteo)

    def localizar(self, clave):
        """recorre las cajitas hasta encontrar la palabra o llegar al final"""
        nodo = self.raiz
        while nodo is not None:
            if clave == nodo.clave:
                return nodo.posteo
            if clave < nodo.clave:
                nodo = nodo.izq
            else:
                nodo = nodo.der
        return []

    def avl_buscar(self, clave):
        """busca una palabra y entrega una copia de su lista de documentos"""
        return self.localizar(clave).copy()

    def avl_inorder(self):
        """recorre las cajitas y entrega las palabras en orden alfabético"""
        claves = []

        def recorrer(nodo):
            # visita la rama izquierda, la cajita actual y luego la derecha
            if nodo is not None:
                recorrer(nodo.izq)
                claves.append(nodo.clave)
                recorrer(nodo.der)

        recorrer(self.raiz)
        return claves

    def avl_verificar(self):
        """revisa que las palabras estén ordenadas y que el árbol siga equilibrado"""
        claves = self.avl_inorder()
        for i in range(1, len(claves)):
            if claves[i - 1] >= claves[i]:
                return False

        def revisar(nodo):
            # revisa las ramas y cuenta sus niveles desde abajo hacia arriba
            if nodo is None:
                return True, -1
            ok_i, h_i = revisar(nodo.izq)
            ok_d, h_d = revisar(nodo.der)
            h = 1 + max(h_i, h_d)
            return ok_i and ok_d and abs(h_i-h_d) <= 1 and nodo.altura == h, h

        return revisar(self.raiz)[0]


# guardar los documentos y buscar sus palabras de varias maneras
class Buscador:
    """mantiene juntos los documentos y las herramientas para buscarlos"""

    def __init__(self):
        self.documentos = []
        self.indice = {}
        self.avl = AVL()
        # la tabla guarda las palabras y el filtro ayuda a descartar búsquedas
        self.tabla = TablaHash()
        self.bloom = Bloom([])

    def reiniciar_corpus(self, ruta):
        """prepara un archivo nuevo antes de reemplazar los documentos actuales

        si algo falla al leerlo, conserva los documentos que ya estaban cargados
        """
        # prepara todo por separado para no perder lo que ya estaba cargado
        documentos = cargar_corpus(ruta)
        indice = construir_indice(documentos)
        avl = AVL()
        # llena el árbol y la tabla con las palabras encontradas
        for clave, (_, posteo) in indice.items():
            avl.avl_insertar(clave, posteo)
        tabla = TablaHash()
        for clave, (_, posteo) in indice.items():
            tabla.hash_insertar(clave, posteo)
        # prepara el filtro usando todas las palabras del índice
        bloom = Bloom(indice)
        self.documentos, self.indice, self.avl = documentos, indice, avl
        self.tabla, self.bloom = tabla, bloom

    def buscar_lineal(self, termino):
        """revisa los documentos uno por uno hasta encontrar la palabra"""
        clave = validar_consulta(termino)
        resultado = []
        for id_doc, tokens in self.documentos:
            if clave in tokens:
                resultado.append(id_doc)
        return resultado

    def buscar(self, termino, modo):
        """elige cómo buscar: revisar documentos, usar el árbol o usar la tabla

        el filtro Bloom puede descartar rápido una palabra, pero la tabla confirma
        si la palabra realmente está
        """
        if modo == 'lineal':
            return self.buscar_lineal(termino)
        if modo == 'avl':
            return self.avl.avl_buscar(validar_consulta(termino))
        clave = validar_consulta(termino)
        if modo == 'hash':
            return self.tabla.hash_buscar(clave)
        if modo == 'bloom_hash':
            if not self.bloom.bloom_podria_estar(clave):
                return []
            return self.tabla.hash_buscar(clave)
        raise ValueError('Modo de búsqueda inválido.')

    def ranking_counting(self, top_k):
        """devuelve las palabras más repetidas usando el método de conteo"""
        return ranking_counting(self.indice, self.avl.avl_inorder(), top_k)

    def ranking_referencia(self, top_k):
        """calcula el mismo tipo de lista con otro método para comparar resultados"""
        return ranking_referencia(self.indice, top_k)

    def verificar_ranking(self):
        """comprueba que los dos métodos entreguen la misma lista"""
        # usa todas las palabras para hacer una comparación completa
        k = max(1, len(self.indice))
        return self.ranking_counting(k) == self.ranking_referencia(k)


    def sugerir(self, termino, max_dist=2):
        """propone palabras parecidas si la palabra buscada no existe

        max_dist indica cuántas letras como máximo pueden cambiarse, agregarse
        o quitarse
        """
        clave = validar_consulta(termino)
        if type(max_dist) is not int or not 0 <= max_dist <= 2:
            raise ValueError('La distancia debe ser un entero entre 0 y 2.')
        if self.tabla.localizar(clave):
            return []
        resultado = []
        for palabra in self.indice:
            # descarta palabras de tamaños muy distintos antes de compararlas
            if abs(len(clave) - len(palabra)) <= max_dist:
                distancia = levenshtein(clave, palabra)
                if distancia <= max_dist:
                    resultado.append((palabra, distancia))
        # primero muestra las palabras más parecidas y luego las ordena por nombre
        return sorted(resultado, key=lambda par: (par[1], par[0]))

    def busqueda_con_sugerencia(self, termino):
        """busca la palabra y solo ofrece sugerencias si no encuentra resultados"""
        ids = self.buscar(termino, 'bloom_hash')
        if ids:
            return ids, []
        return ids, self.sugerir(termino)


if __name__ == '__main__':
    # carga los documentos de ejemplo y muestra las opciones del programa
    motor = Buscador()
    motor.reiniciar_corpus(REFERENCIA)
    while True:
        opcion = input('\n1. Buscar | 2. Cargar CSV | 3. Ranking | 4. Diagnóstico | 0. Salir: ')
        try:
            if opcion == '1':
                # muestra los resultados de cada forma de buscar
                consulta = input('Palabra: ')
                print('Lineal:', motor.buscar(consulta, 'lineal'))
                print('AVL:   ', motor.buscar(consulta, 'avl'))
                print('Hash:  ', motor.buscar(consulta, 'hash'))
                ids, sugerencias = motor.busqueda_con_sugerencia(consulta)
                print('Bloom+hash:', ids)
                if not ids:
                    # si no encontró documentos, muestra palabras parecidas
                    print('Sugerencias:', sugerencias)
            elif opcion == '2':
                # permite usar otro archivo de documentos
                motor.reiniciar_corpus(input('Ruta CSV: '))
                print('Corpus cargado.')
            elif opcion == '3':
                # pregunta cuántas palabras repetidas mostrar
                print(motor.ranking_counting(int(input('Cantidad: '))))
            elif opcion == '4':
                # muestra datos que ayudan a revisar la tabla y el filtro
                print(motor.tabla.hash_diagnostico())
                print('Bloom: n, m, k =', motor.bloom.n, motor.bloom.m, motor.bloom.k)
            elif opcion == '0':
                break
            else:
                print('Opción inválida.')
        except ValueError as error:
            print('Error:', error)
