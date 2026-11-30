import math
import hashlib


class TablaHash:
    """guarda palabras para encontrarlas rápido junto con sus documentos"""

    def __init__(self, M=4):
        # empieza con cuatro espacios para guardar palabras
        self.cubos = [[] for _ in range(M)]
        # cuenta cuántas palabras distintas hay guardadas
        self.V = 0

    def posicion(self, clave):
        """calcula en qué espacio guardar o buscar una palabra"""
        h = 0
        for letra in clave:
            # usa las letras para que una misma palabra siempre llegue al mismo espacio
            h = (31 * h + ord(letra)) % len(self.cubos)
        return h

    def hash_insertar(self, clave, posteo):
        """agrega una palabra o actualiza su lista de documentos"""
        cubo = self.cubos[self.posicion(clave)]
        for i, (palabra, _) in enumerate(cubo):
            if palabra == clave:
                cubo[i] = (clave, posteo.copy())
                return
        # si la palabra no estaba, la guarda en este espacio
        cubo.append((clave, posteo.copy()))
        self.V += 1
        # si la tabla se llena demasiado, crea más espacios y acomoda las palabras
        if self.V / len(self.cubos) > 0.75:
            self.rehash()

    def localizar(self, clave):
        """busca una palabra y entrega sus documentos, o una lista vacía"""
        for palabra, posteo in self.cubos[self.posicion(clave)]:
            if palabra == clave:
                return posteo
        return []

    def hash_buscar(self, clave):
        """busca una palabra y entrega una copia de su lista de documentos"""
        return self.localizar(clave).copy()

    def rehash(self):
        """duplica los espacios y vuelve a colocar en ellos todas las palabras"""
        anteriores = self.cubos
        self.cubos = [[] for _ in range(2 * len(anteriores))]
        for cubo in anteriores:
            for clave, posteo in cubo:
                self.cubos[self.posicion(clave)].append((clave, posteo))

    def hash_diagnostico(self):
        """muestra cuántos espacios y palabras hay y cómo están repartidas"""
        M = len(self.cubos)
        return {'M': M, 'V': self.V, 'alpha': self.V / M,
                'ocupados': sum(bool(c) for c in self.cubos),
                'max_cadena': max(map(len, self.cubos))}


class Bloom:
    """filtro rápido que ayuda a descartar palabras que no están

    puede decir que una palabra quizá está cuando no es cierto, pero no descarta
    una palabra que sí se agregó al filtro
    """

    def __init__(self, vocabulario, p0=0.01):
        """prepara el filtro con las palabras recibidas"""
        self.bloom_construir(vocabulario, p0)

    def bloom_construir(self, vocabulario, p0=0.01):
        """elige el tamaño del filtro y marca las posiciones de cada palabra"""
        # guarda una sola copia de cada palabra
        claves = set(vocabulario)
        self.n = len(claves)
        if not 0 < p0 < 1:
            raise ValueError('p0 debe estar entre 0 y 1.')
        self.m = max(1, math.ceil(-self.n * math.log(p0) / math.log(2)**2))
        self.k = max(1, round(self.m / max(1, self.n) * math.log(2)))
        # cada grupo de ocho posiciones se guarda junto en una pieza de memoria
        self.bits = bytearray((self.m + 7) // 8)
        for clave in claves:
            self.bloom_agregar(clave)

    def posiciones(self, clave):
        """genera las posiciones del filtro que corresponden a una palabra"""
        for i in range(self.k):
            # cambia el número para obtener una posición distinta en cada vuelta
            datos = (str(i) + ':' + clave).encode('utf-8')
            yield int.from_bytes(hashlib.sha256(datos).digest(), 'big') % self.m

    def bloom_agregar(self, clave):
        """marca en el filtro las posiciones de una palabra"""
        for p in self.posiciones(clave):
            # enciende el pequeño interruptor que corresponde a esta posición
            self.bits[p // 8] |= 1 << (p % 8)

    def bloom_podria_estar(self, clave):
        """dice si una palabra falta seguro o si quizá está"""
        for p in self.posiciones(clave):
            # un interruptor apagado demuestra que la palabra no se agregó
            if not self.bits[p // 8] & (1 << (p % 8)):
                return False
        # todos los interruptores están encendidos, pero la tabla debe confirmar
        return True

    def bloom_evaluar(self, ausentes):
        """calcula qué parte de las palabras ausentes parece estar en el filtro"""
        # las palabras de prueba deben faltar de verdad
        if not ausentes:
            raise ValueError('Se requieren consultas ausentes.')
        # cuenta las veces que el filtro cree que una palabra ausente quizá está
        fp = sum(self.bloom_podria_estar(p) for p in ausentes)
        return fp / len(ausentes)

    def tasa_teorica(self):
        """estima la posibilidad de que el filtro dé un falso aviso"""
        return (1 - math.exp(-self.k * self.n / self.m))**self.k


def validar_k(k):
    """revisa que la cantidad de resultados pedida sea un entero positivo"""
    if type(k) is not int or k <= 0:
        raise ValueError('top_k debe ser un entero positivo.')


def ranking_counting(indice, claves, top_k):
    """ordena las palabras más repetidas usando sus cantidades

    cuando dos palabras aparecen lo mismo, conserva el orden alfabético que
    ya tienen las claves
    """
    validar_k(top_k)
    # las palabras ya están en orden alfabético gracias al árbol
    fmax = max((f for f, _ in indice.values()), default=0)
    # cuenta cuántas palabras aparecen cada cantidad de veces
    conteos = [0] * (fmax + 1)
    for palabra in claves:
        conteos[indice[palabra][0]] += 1
    # calcula dónde debe empezar cada grupo, desde la cantidad más alta
    posiciones = [0] * (fmax + 1)
    for f in range(fmax - 1, 0, -1):
        posiciones[f] = posiciones[f + 1] + conteos[f + 1]
    resultado = [None] * len(claves)
    for palabra in claves:
        f = indice[palabra][0]
        # coloca la palabra en su lugar y avanza para la siguiente del grupo
        resultado[posiciones[f]] = (palabra, f)
        posiciones[f] += 1
    # entrega solo la cantidad de resultados que se pidió
    return resultado[:top_k]


def ranking_referencia(indice, top_k):
    """ordena todas las palabras por cantidad y después por orden alfabético"""
    validar_k(top_k)
    pares = [(p, f) for p, (f, _) in indice.items()]
    return sorted(pares, key=lambda par: (-par[1], par[0]))[:top_k]
