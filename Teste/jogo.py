"""Modelo de RPG de texto. Execute com python3 jogo.py."""
import json
import random
from pathlib import Path

CLASSES = {
    "Guerreiro": ("tecnica", "Golpe firme"),
    "Arqueiro": ("tecnica", "Tiro preciso"),
    "Mago": ("magia", "Chama arcana"),
    "Artífice": ("comando", "Ativar autômato"),
    "Ladino": ("tecnica", "Ataque ágil"),
    "Monge": ("tecnica", "Punho vital"),
    "Domador": ("comando", "Ordenar investida"),
    "Bardo": ("magia", "Canção vital"),
    "Paladino": ("tecnica", "Golpe sagrado"),
    "Sacerdote": ("magia", "Luz restauradora"),
}
ATRIBUTOS = ("constituicao", "destreza", "forca", "carisma", "fe",
             "inteligencia", "sorte", "agilidade")
SLOTS = ("arma", "capacete", "peitoral", "calca", "bota",
         "talisma1", "talisma2", "talisma3", "talisma4", "secundaria", "anel")
# Bônus de exemplo, usados no cálculo de combate.
ITENS = {
    "Lâmina leve": ("arma", "leve", 3),
    "Arco simples": ("arma", "precisao", 3),
    "Lâmina média": ("arma", "media", 4),
    "Martelo pesado": ("arma", "pesada", 5),
    "Elmo": ("capacete", "defesa", 1),
    "Couraça": ("peitoral", "defesa", 2),
    "Grevas": ("calca", "defesa", 1),
    "Botas": ("bota", "agilidade", 2),
    "Talismã lúcido": ("talisma", "inteligencia", 2),
    "Foco secundário": ("secundaria", "magia", 2),
    "Anel da fé": ("anel", "fe", 2),
}
POSTURAS = {
    "Guarda": {"buff": "defesa", "valor": 3, "desbloqueia": None},
    "Avanço": {"buff": "dano", "valor": 2, "desbloqueia": "Ruptura"},
}
MAGIAS = {
    "Chama arcana": ("fogo", "ataque", "inteligencia"),
    "Luz restauradora": ("luz", "cura", "fe"),
    "Canção vital": ("canção", "cura", "carisma"),
    "Vigor arcano": ("arcano", "buff", "inteligencia"),
    "Enfraquecer": ("fé", "debuff", "fe"),
    "Explosão ígnea": ("fogo", "ataque", "inteligencia"),
}
MODS = {"Potência": (2, "mais efeito"), "Economia": (-1, "menos efeito"),
        "Alcance": (1, "mais precisão"), "Lentidão": (-1, "mais demora")}
TECNICAS = {"Ruptura": "Avanço", "Passo veloz": None, "Impacto vital": None}
LIVROS = {
    "Manual do guerreiro": {"classe": "Guerreiro", "recompensas": ["Guarda", "Avanço", "Ruptura"]},
    "Grimório de fogo": {"classe": "Mago", "recompensas": ["Potência", "Economia", "Explosão ígnea"]},
    "Cânticos": {"classe": "Bardo", "recompensas": ["Canção vital", "Alcance", "Vigor arcano"]},
    "Manual de ordens": {"classe": None, "recompensas": ["Comando", "Guarda", "Ruptura"]},
    "Guia do arqueiro": {"classe": "Arqueiro", "recompensas": ["Guarda", "Passo veloz", "Avanço"]},
    "Caderno do artífice": {"classe": "Artífice", "recompensas": ["Guarda", "Comando", "Avanço"]},
    "Sombras": {"classe": "Ladino", "recompensas": ["Guarda", "Passo veloz", "Avanço"]},
    "Caminho do monge": {"classe": "Monge", "recompensas": ["Guarda", "Impacto vital", "Avanço"]},
    "Laços do domador": {"classe": "Domador", "recompensas": ["Guarda", "Comando", "Avanço"]},
    "Juramento": {"classe": "Paladino", "recompensas": ["Guarda", "Avanço", "Ruptura"]},
    "Escrituras": {"classe": "Sacerdote", "recompensas": ["Enfraquecer", "Vigor arcano", "Potência"]},
}

class Jogo:
    def __init__(self, nome, classe, rng=None):
        if classe not in CLASSES:
            raise ValueError("Classe desconhecida")
        self.rng = rng or random.Random()
        self.p = dict(nome=nome, classe=classe, nivel=1, exp=0,
                      atributos={a: 10 for a in ATRIBUTOS},
                      hp=0, mp=0, vg=0, inventario=["Lâmina leve", "Elmo", "Talismã lúcido", "Sucata", "Sucata"],
                      equipamento={s: None for s in SLOTS}, livros={}, desbloqueios=[],
                      postura=None, vitorias=0, buffs={}, aliado=None)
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

    def ler(self, livro, progresso=25):
        if livro not in self.p["inventario"] or livro not in LIVROS:
            raise ValueError("Livro indisponível")
        if progresso <= 0:
            raise ValueError("Progresso inválido")
        dados = LIVROS[livro]
        if dados["classe"] and dados["classe"] != self.p["classe"]:
            raise ValueError("Livro destinado a outra classe")
        antes = self.p["livros"].get(livro, 0)
        depois = min(100, antes + progresso)
        self.p["livros"][livro] = depois
        novos = []
        for limite, recompensa in zip((25, 60, 100), dados["recompensas"]):
            if depois >= limite and recompensa not in self.p["desbloqueios"]:
                self.p["desbloqueios"].append(recompensa)
                novos.append(recompensa)
        return depois, novos

    def postura(self, nome):
        if nome not in POSTURAS or nome not in self.p["desbloqueios"]:
            raise ValueError("Postura bloqueada")
        self.p["postura"] = nome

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

    def ganhar_exp(self, exp):
        self.p["exp"] += exp
        while self.p["exp"] >= 100*self.p["nivel"]:
            self.p["exp"] -= 100*self.p["nivel"]
            self.p["nivel"] += 1
            for a in ATRIBUTOS:
                self.p["atributos"][a] += 1
            self.descansar()

    def tempo(self):
        return max(2, 20 - self.atributo("agilidade")//2)

    def inimigo(self):
        n = self.p["nivel"]
        return {"nome": self.rng.choice(["Slime", "Criatura da névoa", "Sentinela"]),
                "hp": 28+9*n, "dano": 4+2*n, "tempo": 15}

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

    def salvar(self, caminho):
        Path(caminho).write_text(json.dumps(self.p, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def carregar(cls, caminho):
        p = json.loads(Path(caminho).read_text(encoding="utf-8"))
        jogo = cls(p["nome"], p["classe"])
        jogo.p = p
        return jogo

def escolher(opcoes, titulo="Escolha"):
    print("\n" + titulo)
    for i, opcao in enumerate(opcoes, 1):
        print(f"{i}. {opcao}")
    while True:
        resposta = input("> ").strip()
        if resposta.isdigit() and 1 <= int(resposta) <= len(opcoes):
            return opcoes[int(resposta)-1]
        print("Escolha um número da lista.")


def combate(jogo):
    inimigo = jogo.inimigo()
    print(f"Encontro com {inimigo['nome']}!")
    tempo = 0
    proximo_inimigo = inimigo["tempo"]
    while jogo.p["hp"] > 0 and inimigo["hp"] > 0:
        p = jogo.p
        print(f"HP {p['hp']} | MP {p['mp']} | VG {p['vg']} | Inimigo {inimigo['hp']}")
        acoes = [a for a in jogo.acoes() if a != "Escolher aliado"]
        posturas = [x for x in POSTURAS if x in p["desbloqueios"]]
        if posturas:
            acoes += ["Mudar postura"]
        acao = escolher(acoes, "Ações")
        try:
            if acao == "Mudar postura":
                jogo.postura(escolher(posturas, "Posturas"))
                mensagem, duracao = "Postura alterada.", jogo.tempo()
            else:
                mods = []
                if acao in MAGIAS:
                    disponiveis = [m for m in MODS if m in p["desbloqueios"]]
                    while disponiveis:
                        m = escolher(disponiveis + ["Concluir"], "Modificadores")
                        if m == "Concluir":
                            break
                        mods.append(m)
                        disponiveis.remove(m)
                if acao == "Fabricar":
                    receita = escolher(["Elmo", "Foco secundário", "Botas"], "Receitas")
                    mensagem, duracao = "Fabricou " + jogo.craftar(receita), 12
                else:
                    mensagem, duracao = jogo.agir(inimigo, acao, mods)
            print(mensagem)
        except ValueError as erro:
            print(erro)
            continue
        for chave, buff in list(p.get("buffs", {}).items()):
            buff["turnos"] -= 1
            if buff["turnos"] <= 0:
                del p["buffs"][chave]
        tempo += duracao
        while proximo_inimigo <= tempo and inimigo["hp"] > 0 and p["hp"] > 0:
            print(jogo.resposta(inimigo))
            proximo_inimigo += inimigo["tempo"]
    if jogo.p["hp"] > 0:
        print("Vitória! Recompensa:", jogo.vitoria(), "| 35 EXP")
    else:
        print("Derrota. Volte ao acampamento para recuperar seus recursos.")
        jogo.descansar()


def inventario(jogo):
    while True:
        p = jogo.p
        print("\nEquipado:", {k: v for k, v in p["equipamento"].items() if v})
        print("Inventário:", ", ".join(p["inventario"]) or "Vazio")
        opcao = escolher(["Equipar", "Voltar"])
        if opcao == "Voltar":
            return
        itens = [i for i in p["inventario"] if i in ITENS]
        if not itens:
            print("Nenhum equipamento disponível.")
            continue
        item = escolher(itens)
        tipo = ITENS[item][0]
        slot = escolher([s for s in SLOTS if s.startswith("talisma")], "Talismã") if tipo == "talisma" else tipo
        jogo.equipar(item, slot)


def biblioteca(jogo):
    livros = [l for l in LIVROS if l in jogo.p["inventario"]]
    livro = escolher([f"{l} ({jogo.p['livros'].get(l, 0)}%)" for l in livros] + ["Voltar"])
    if livro == "Voltar":
        return
    nome = livros[[f"{l} ({jogo.p['livros'].get(l, 0)}%)" for l in livros].index(livro)]
    try:
        progresso, novos = jogo.ler(nome)
        print(f"Leitura: {progresso}%. Desbloqueado: {', '.join(novos) or 'nada novo'}")
    except ValueError as erro:
        print(erro)


def principal():
    save = Path(__file__).with_name("partida.json")
    inicio = escolher(["Nova partida"] + (["Continuar"] if save.exists() else []) + ["Sair"], "HELLIX RPG — Modelo de teste")
    if inicio == "Sair":
        return
    if inicio == "Continuar":
        jogo = Jogo.carregar(save)
    else:
        nome = input("Nome do personagem: ").strip() or "Aventureiro"
        jogo = Jogo(nome, escolher(list(CLASSES), "Classe"))
    while True:
        p = jogo.p
        print(f"\n{p['nome']} — {p['classe']} | Nível {p['nivel']} | EXP {p['exp']}")
        print(f"HP {p['hp']} | MP {p['mp']} | VG {p['vg']}")
        opcoes = ["Explorar", "Inventário", "Ler livro", "Postura", "Status",
                  "Descansar", "Salvar", "Sair"]
        if p["classe"] in ("Artífice", "Domador"):
            opcoes.append("Escolher aliado")
        op = escolher(opcoes, "Acampamento")
        if op == "Explorar":
            combate(jogo)
        elif op == "Inventário":
            inventario(jogo)
        elif op == "Ler livro":
            biblioteca(jogo)
        elif op == "Postura":
            opcoes = [s for s in POSTURAS if s in p["desbloqueios"]]
            if opcoes:
                jogo.postura(escolher(opcoes))
            else:
                print("Leia um livro para desbloquear posturas.")
        elif op == "Escolher aliado":
            tipos = ["Autômato", "Torreta"] if p["classe"] == "Artífice" else ["Animal"]
            p["aliado"] = escolher(tipos, "Aliados")
        elif op == "Status":
            print("Atributos:", {a: jogo.atributo(a) for a in ATRIBUTOS})
            print("Ações:", jogo.acoes(), "| Desbloqueios:", p["desbloqueios"], "| Postura:", p["postura"])
        elif op == "Descansar":
            jogo.descansar()
            p["buffs"] = {}
            print("Recursos recuperados.")
        elif op == "Salvar":
            jogo.salvar(save)
            print("Partida salva.")
        else:
            return


if __name__ == "__main__":
    try:
        principal()
    except (EOFError, KeyboardInterrupt):
        print("\nPartida encerrada.")
