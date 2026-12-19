import random
from personagens.atributos import ATRIBUTOS
from habilidades.habilidade import CLASSES
from habilidades.livros import LIVROS
from inventario.item import ITENS, SLOTS
from sistemas.iniciativa import duracao

class Personagem:
    def __init__(self, nome, classe, rng=None):
        if classe not in CLASSES:
            raise ValueError("Classe desconhecida")
        self.rng = rng or random.Random()
        self.p = dict(nome=nome, classe=classe, nivel=1, exp=0,
                      atributos={a: 10 for a in ATRIBUTOS},
                      hp=0, mp=0, vg=0, inventario=["Lâmina leve", "Elmo", "Talismã lúcido", "Sucata", "Sucata"],
                      equipamento={s: None for s in SLOTS}, livros={}, desbloqueios=[],
                      postura=None, vitorias=0, buffs={}, aliado=None, pontos_status=0)
        fortes = {
            "Guerreiro": ("forca", "constituicao"), "Arqueiro": ("destreza", "agilidade"),
            "Mago": ("inteligencia",), "Artífice": ("inteligencia", "carisma"),
            "Ladino": ("destreza", "agilidade"), "Monge": ("fe", "constituicao"),
            "Domador": ("carisma",), "Bardo": ("carisma", "inteligencia"),
            "Paladino": ("forca", "fe"), "Sacerdote": ("fe", "inteligencia"),
        }
        for atributo in fortes[classe]:
            self.p["atributos"][atributo] += 3
        if classe == "Artífice":
            self.p["aliado"] = "Autômato"
        elif classe == "Domador":
            self.p["aliado"] = "Animal"
        self.p["equipamento"]["arma"] = "Lâmina leve"
        self.p["inventario"].remove("Lâmina leve")
        self.p["inventario"] += list(LIVROS)
        self.descansar()

    def atributo(self, nome):
        valor = self.p["atributos"][nome]
        for item in self.p["equipamento"].values():
            if item:
                _, efeito, bonus = ITENS[item]
                if efeito == nome:
                    valor += bonus
        return valor

    def maximos(self):
        n = self.p["nivel"]
        return (50 + 3*self.atributo("constituicao") + 5*(n-1),
                20 + 2*self.atributo("inteligencia"),
                20 + 2*self.atributo("constituicao"))

    def descansar(self):
        self.p["hp"], self.p["mp"], self.p["vg"] = self.maximos()

    def ajustar(self):
        for k, m in zip(("hp", "mp", "vg"), self.maximos()):
            self.p[k] = min(self.p[k], m)

    def ganhar_exp(self, exp):
        self.p["exp"] += exp
        while self.p["exp"] >= 100*self.p["nivel"]:
            self.p["exp"] -= 100*self.p["nivel"]
            self.p["nivel"] += 1
            self.p["pontos_status"] = self.p.get("pontos_status", 0) + 4
            self.descansar()

    def distribuir(self, distribuicao):
        if any(a not in ATRIBUTOS or type(v) is not int or v < 0
               for a, v in distribuicao.items()):
            raise ValueError("Distribuição inválida.")
        total = sum(distribuicao.values())
        if total > self.p.get("pontos_status", 0):
            raise ValueError("Pontos insuficientes.")
        for atributo, pontos in distribuicao.items():
            self.p["atributos"][atributo] += pontos
        self.p["pontos_status"] = self.p.get("pontos_status", 0) - total
        self.ajustar()

    def tempo(self):
        return duracao(self.atributo("agilidade"))

    def inimigo(self):
        n = self.p["nivel"]
        return {"nome": self.rng.choice(["Slime", "Criatura da névoa", "Sentinela"]),
                "hp": 28+9*n, "dano": 4+2*n,
                "agilidade": self.rng.randint(8, 12) + n}
