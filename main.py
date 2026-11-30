"""programa que busca palabras dentro de varios documentos"""

import csv
import re
import unicodedata
from pathlib import Path

# guarda la version y la direccion del archivo de documentos de ejemplo
VERSION = 'E1-v1.0'
REFERENCIA = Path(__file__).parent / 'datos' / 'documentos_referencia.csv'


# preparar el texto y leer los documentos
def normalizar(texto):
    """pone las letras en una forma comun y las convierte a minusculas"""
    return unicodedata.normalize('NFKC', texto).casefold()


def tokenizar(texto):
    """separa el texto en palabras y numeros, e ignora signos como comas"""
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
    """lee el archivo de documentos y entrega cada ID junto con sus palabras

    revisa que el archivo tenga las columnas esperadas, que cada documento tenga
    un ID distinto y que haya al menos una palabra para buscar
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


# hacer una guia de palabras para encontrar rapido sus documentos
def construir_indice(documentos):
    """arma una guia que indica en que documentos aparece cada palabra

    tambien cuenta cuantas veces aparece cada palabra y guarda cada documento
    una sola vez en la lista de resultados
    """
    indice = {}
    # los documentos ya estan ordenados por su ID
    for id_doc, tokens in documentos:
        for palabra in tokens:
            frecuencia, ids = indice.get(palabra, (0, []))
            if not ids or ids[-1] != id_doc:
                ids.append(id_doc)
            indice[palabra] = (frecuencia + 1, ids)
    return indice


# guardar las palabras en un arbol que se mantiene equilibrado
class Nodo:
    """cada cajita guarda una palabra, sus documentos y sus dos ramas"""

    def __init__(self, clave, posteo):
        self.clave = clave
        self.posteo = posteo.copy()
        self.altura = 0
        self.izq = None
        self.der = None


def altura(nodo):
    """cuenta los niveles de esta rama; una rama vacia vale menos uno"""
    if nodo is None:
        return -1
    return nodo.altura


def actualizar(nodo):
    """actualiza cuantos niveles tiene esta cajita y sus ramas"""
    nodo.altura = 1 + max(altura(nodo.izq), altura(nodo.der))


def balance(nodo):
    """compara la altura de la rama izquierda con la de la derecha"""
    return altura(nodo.izq) - altura(nodo.der)


def rotar_derecha(nodo):
    """mueve las cajitas para enderezar una rama que se inclino a la izquierda"""
    nueva = nodo.izq
    nodo.izq = nueva.der
    nueva.der = nodo
    actualizar(nodo)
    actualizar(nueva)
    return nueva


def rotar_izquierda(nodo):
    """mueve las cajitas para enderezar una rama que se inclino a la derecha"""
    nueva = nodo.der
    nodo.der = nueva.izq
    nueva.izq = nodo
    actualizar(nodo)
    actualizar(nueva)
    return nueva


def insertar(nodo, clave, posteo):
    """coloca una palabra, o actualiza sus documentos si ya estaba"""
    if nodo is None:
        return Nodo(clave, posteo)
    if clave < nodo.clave:
        nodo.izq = insertar(nodo.izq, clave, posteo)
    elif clave > nodo.clave:
        nodo.der = insertar(nodo.der, clave, posteo)
    else:
        nodo.posteo = posteo.copy()  # actualiza la palabra sin crear otra cajita
        return nodo

    actualizar(nodo)
    # si un lado queda mucho mas alto, mueve cajitas para recuperar el equilibrio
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
        """agrega una palabra y la lista de documentos donde aparece"""
        # la lista de documentos debe estar ordenada y no repetir IDs
        self.raiz = insertar(self.raiz, clave, posteo)

    def avl_buscar(self, clave):
        """busca una palabra y entrega los IDs de los documentos donde aparece

        si no encuentra la palabra, entrega una lista vacia
        """
        nodo = self.raiz
        while nodo is not None:
            if clave == nodo.clave:
                return nodo.posteo.copy()
            if clave < nodo.clave:
                nodo = nodo.izq
            else:
                nodo = nodo.der
        return []

    def avl_inorder(self):
        """recorre las palabras del arbol y las entrega en orden alfabetico"""
        claves = []

        def recorrer(nodo):
            # visita primero la rama izquierda, luego la cajita y despues la derecha
            if nodo is not None:
                recorrer(nodo.izq)
                claves.append(nodo.clave)
                recorrer(nodo.der)

        recorrer(self.raiz)
        return claves

    def avl_verificar(self):
        """revisa que las palabras y las ramas del arbol esten bien acomodadas"""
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


# mantener los documentos y buscar en ellos
class Buscador:
    """guarda los documentos y las dos formas de buscar en ellos"""

    def __init__(self):
        self.documentos = []
        self.indice = {}
        self.avl = AVL()

    def reiniciar_corpus(self, ruta):
        """prepara un archivo nuevo antes de reemplazar los documentos actuales

        si el archivo tiene un problema, conserva los documentos anteriores
        """
        # primero prepara todo por separado para no perder lo que ya estaba cargado
        documentos = cargar_corpus(ruta)
        indice = construir_indice(documentos)
        avl = AVL()
        for clave, (_, posteo) in indice.items():
            avl.avl_insertar(clave, posteo)
        self.documentos, self.indice, self.avl = documentos, indice, avl

    def buscar_lineal(self, termino):
        """revisa los documentos uno por uno para encontrar la palabra"""
        clave = validar_consulta(termino)
        resultado = []
        for id_doc, tokens in self.documentos:
            if clave in tokens:
                resultado.append(id_doc)
        return resultado

    def buscar(self, termino, modo):
        """elige si busca revisando documentos o usando el arbol de palabras"""
        if modo == 'lineal':
            return self.buscar_lineal(termino)
        if modo == 'avl':
            return self.avl.avl_buscar(validar_consulta(termino))
        raise ValueError('En E1 los modos son lineal y avl.')


if __name__ == '__main__':
    # muestra opciones para buscar, cargar otro archivo o salir del programa
    motor = Buscador()
    motor.reiniciar_corpus(REFERENCIA)
    while True:
        opcion = input('\n1. Buscar | 2. Cargar CSV | 0. Salir: ')
        try:
            if opcion == '1':
                # muestra el resultado de las dos formas de buscar
                consulta = input('Palabra: ')
                print('Lineal:', motor.buscar(consulta, 'lineal'))
                print('AVL:   ', motor.buscar(consulta, 'avl'))
            elif opcion == '2':
                # si el archivo nuevo falla, se conservan los documentos anteriores
                motor.reiniciar_corpus(input('Ruta CSV: '))
                print('Corpus cargado.')
            elif opcion == '0':
                break
            else:
                print('Opción inválida.')
        except ValueError as error:
            print('Error:', error)
