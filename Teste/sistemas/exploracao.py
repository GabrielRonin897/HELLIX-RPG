from habilidades.habilidade import POSTURAS
from habilidades.magia import MAGIAS, MODS
from habilidades.livros import LIVROS
from inventario.item import ITENS, SLOTS
from sistemas.menu import escolher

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
