from habilidades.habilidade import CLASSES, POSTURAS
from habilidades.tecnica import TECNICAS
from habilidades.magia import MAGIAS, MODS
from inventario.item import ITENS

class Combate:
    def acoes(self):
        tipo, nome = CLASSES[self.p["classe"]]
        a = ["Ataque", nome]
        if self.p["classe"] in ("Artífice", "Domador"):
            a += ["Comando: defender"]
            a += ["Comando: recuperar", "Escolher aliado"]
        if self.p["classe"] == "Artífice":
            a += ["Fabricar"]
        for tecnica, exigida in TECNICAS.items():
            if tecnica in self.p["desbloqueios"] and (exigida is None or self.p["postura"] == exigida):
                a.append(tecnica)
        if self.p["classe"] in ("Artífice", "Domador"):
            a.append("Comando: atacar")
        for x in self.p["desbloqueios"]:
            if x in MAGIAS and x not in a:
                a.append(x)
        return a

    def agir(self, inimigo, acao, modificadores=()):
        if acao not in self.acoes():
            raise ValueError("Ação indisponível")
        p = self.p
        if acao == "Fabricar":
            return "Fabricou " + self.craftar(), 12
        if acao == CLASSES[p["classe"]][1] and p["classe"] in ("Artífice", "Domador"):
            acao = "Comando: atacar"
        if acao == "Escolher aliado":
            raise ValueError("Escolha o aliado no acampamento.")
        if acao == "Comando: recuperar":
            p["hp"] = min(self.maximos()[0], p["hp"] + self.atributo("carisma")//2)
            return "Aliado recuperou sua vida.", 12
        if acao == "Comando: atacar":
            dano = 3 + self.atributo("carisma")//2 + self.p["nivel"]
            if self.p.get("aliado") in ("Torreta", "Autômato"):
                dano += 2
            inimigo["hp"] = max(0, inimigo["hp"]-dano)
            return f"Servo causou {dano} de dano.", 10
        if acao == "Comando: defender":
            p["vg"] = min(self.maximos()[2], p["vg"]+5)
            p["protecao"] = 3 + self.atributo("carisma")//3
            return "Aliado protege você e recupera vigor.", 10
        magia = acao in MAGIAS
        if modificadores and not magia:
            raise ValueError("Modificadores exigem magia")
        if len(set(modificadores)) != len(modificadores) or any(m not in MODS or m not in p["desbloqueios"] for m in modificadores):
            raise ValueError("Modificador indisponível")
        saldo = sum(MODS[m][0] for m in modificadores)
        if saldo > 2:
            raise ValueError("Saldo máximo de modificadores: 2")
        custo = max(1, 6 + (2 if "Potência" in modificadores else 0)
                    - (2 if "Economia" in modificadores else 0)
                    + (1 if "Alcance" in modificadores else 0)) if magia else (0 if acao == "Ataque" else 5)
        recurso = "mp" if magia else "vg"
        if p[recurso] < custo:
            raise ValueError("Recurso insuficiente")
        p[recurso] -= custo
        if magia:
            _, efeito, atributo = MAGIAS[acao]
            base = self.atributo(atributo) + self.atributo("inteligencia")//3
            if efeito == "cura":
                antes = p["hp"]
                p["hp"] = min(self.maximos()[0], p["hp"]+base+saldo)
                return f"Cura: {p['hp']-antes}", self.tempo()
            if efeito == "buff":
                p.setdefault("buffs", {})["magia"] = {"valor": max(1, base//3+saldo), "turnos": 3}
                return "Magia fortalecida por três ações.", self.tempo()
            if efeito == "debuff":
                inimigo["enfraquecido"] = max(1, base//3 + saldo)
                return "Inimigo enfraquecido.", self.tempo() + (3 if "Lentidão" in modificadores else 0)
            bonus = p.get("buffs", {}).get("magia", {}).get("valor", 0)
            dano = max(1, base+saldo+bonus+(2 if p["equipamento"]["secundaria"] else 0))
        else:
            arma = p["equipamento"]["arma"]
            tipo, bonus = (ITENS[arma][1:]) if arma else ("leve", 0)
            attr = "forca" if tipo == "pesada" else "destreza"
            dano = self.atributo(attr)//2 + bonus + (3 if acao != "Ataque" else 0)
            if tipo == "pesada":
                dano += self.atributo("forca")//3
            elif tipo == "media":
                dano += self.atributo("forca")//3
            if acao == "Golpe sagrado":
                dano += self.atributo("fe")//3
            if p["postura"] == "Avanço":
                dano += 2
            if acao == "Ruptura":
                dano += 3
            if acao == "Impacto vital":
                dano += self.atributo("fe")//3
            if acao == "Passo veloz":
                dano += self.atributo("agilidade")//3
        chance = min(95, 70+self.atributo("destreza")//2)
        if "Alcance" in modificadores:
            chance = min(99, chance+5)
        if self.rng.randint(1, 100) > chance:
            return "Errou.", self.tempo()
        if self.rng.randint(1, 100) <= min(35, self.atributo("sorte")//2):
            dano *= 2
        inimigo["hp"] = max(0, inimigo["hp"]-dano)
        return f"{acao}: {dano} de dano.", max(2, self.tempo() + (3 if "Lentidão" in modificadores else 0) - (2 if acao == "Passo veloz" else 0))

    def resposta(self, inimigo):
        esquiva = min(35, (self.atributo("agilidade")+self.atributo("sorte"))//3)
        if self.rng.randint(1, 100) <= esquiva:
            return "Você esquivou."
        defesa = sum(ITENS[i][2] for i in self.p["equipamento"].values()
                    if i and ITENS[i][1] == "defesa")
        if self.p["postura"] == "Guarda":
            defesa += 3
        if self.rng.randint(1, 100) <= self.atributo("sorte")//2:
            defesa += 2
        defesa += self.p.pop("protecao", 0)
        dano = max(1, inimigo["dano"]-defesa-inimigo.get("enfraquecido", 0))
        self.p["hp"] = max(0, self.p["hp"]-dano)
        return f"Inimigo causou {dano} de dano."

    def vitoria(self):
        self.p["vitorias"] += 1
        self.ganhar_exp(35)
        item = self.rng.choice(list(ITENS)) if self.rng.randint(1, 100) <= 40+self.atributo("sorte") else "Sucata"
        self.p["inventario"].append(item)
        return item
