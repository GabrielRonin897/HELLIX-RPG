from inventario.item import ITENS
from inventario.equipamento import Equipamento

class Inventario(Equipamento):
    def craftar(self, receita="Elmo"):
        if self.p["classe"] != "Artífice":
            raise ValueError("Somente o Artífice fabrica")
        receitas = {"Elmo": 1, "Foco secundário": 2, "Botas": 2}
        if receita not in receitas:
            raise ValueError("Receita desconhecida")
        if self.p["inventario"].count("Sucata") < receitas[receita]:
            raise ValueError("Sucata insuficiente")
        for _ in range(receitas[receita]):
            self.p["inventario"].remove("Sucata")
        self.p["inventario"].append(receita)
        return receita
