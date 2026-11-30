"""Adaptador con las firmas de la Parte B."""
from main import Buscador

motor = Buscador()


def cargar(ruta):
    motor.reiniciar_corpus(ruta)


def buscar(termino, modo):
    return motor.buscar(termino, modo)


def ranking(k):
    raise NotImplementedError('Ranking corresponde a E2.')


def sugerir(termino, max_dist=2):
    raise NotImplementedError('Sugerencias corresponden a E3.')
