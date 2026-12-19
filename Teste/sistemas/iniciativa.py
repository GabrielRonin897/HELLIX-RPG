"""Fila de iniciativa. Cada participante volta a agir no seu próprio instante."""
import heapq

def duracao(agilidade):
    return max(2, 20 - agilidade // 2)

class Iniciativa:
    PRIORIDADE = {"jogador": 0, "aliado": 1, "inimigo": 2}

    def __init__(self, participantes):
        self.agora = 0
        self.fila = []
        for participante in participantes:
            self.agendar(participante, 0)

    def agendar(self, participante, espera):
        if espera < 0:
            raise ValueError("Espera inválida")
        heapq.heappush(self.fila, (self.agora + espera, self.PRIORIDADE[participante], participante))

    def proximo(self):
        self.agora, _, participante = heapq.heappop(self.fila)
        return participante

    def esperas(self):
        return {nome: max(0, instante-self.agora) for instante, _, nome in self.fila}

# Agilidade própria de cada aliado de exemplo.
AGILIDADE_ALIADO = {"Autômato": 10, "Torreta": 6, "Animal": 15}
