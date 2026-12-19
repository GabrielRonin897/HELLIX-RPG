from inventario.item import ITENS, SLOTS

class Equipamento:
    def equipar(self, item, slot):
        if item not in self.p["inventario"] or item not in ITENS or slot not in SLOTS:
            raise ValueError("Item ou slot inválido")
        tipo = ITENS[item][0]
        if tipo != slot and not (tipo == "talisma" and slot.startswith("talisma")):
            raise ValueError("Item não cabe nesse slot")
        antigo = self.p["equipamento"][slot]
        self.p["inventario"].remove(item)
        if antigo:
            self.p["inventario"].append(antigo)
        self.p["equipamento"][slot] = item
        self.ajustar()
