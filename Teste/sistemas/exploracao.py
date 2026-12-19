from sistemas.iniciativa import Iniciativa, duracao, AGILIDADE_ALIADO
from habilidades.habilidade import POSTURAS
from habilidades.magia import MAGIAS, MODS
from habilidades.livros import LIVROS
from inventario.item import ITENS, SLOTS
from sistemas.menu import escolher

def combate(jogo):
    inimigo = jogo.inimigo()
    p = jogo.p
    print(f"Encontro com {inimigo['nome']}!")
    tem_aliado = p.get("aliado") is not None
    fila = Iniciativa(["jogador", "inimigo"] + (["aliado"] if tem_aliado else []))
    ordem = "Comando: atacar"
    while p["hp"] > 0 and inimigo["hp"] > 0:
        participante = fila.proximo()
        if participante == "inimigo":
            print(inimigo["nome"] + " — " + jogo.resposta(inimigo))
            espera = duracao(inimigo["agilidade"])
            fila.agendar("inimigo", espera)
            print(f"{inimigo['nome']} volta a agir em {espera}.")
            continue
        if participante == "aliado":
            mensagem, _ = jogo.agir(inimigo, ordem)
            print(p["aliado"] + " — " + mensagem)
            espera = duracao(AGILIDADE_ALIADO.get(p["aliado"], 10) + p["nivel"] - 1)
            fila.agendar("aliado", espera)
            print(f"{p['aliado']} volta a agir em {espera}.")
            ordem = "Comando: atacar"
            continue
        print(f"Tempo {fila.agora} | HP {p['hp']} | MP {p['mp']} | VG {p['vg']} | Inimigo {inimigo['hp']}")
        print("Próximas ações em:", fila.esperas())
        acoes = [a for a in jogo.acoes() if a != "Escolher aliado"]
        posturas = [x for x in POSTURAS if x in p["desbloqueios"]]
        if posturas:
            acoes += ["Mudar postura"]
        acao = escolher(acoes, "Ações")
        try:
            comandos = {"Comando: atacar", "Comando: defender", "Comando: recuperar"}
            if tem_aliado and (acao in comandos or acao in ("Ativar autômato", "Ordenar investida")):
                ordem = acao if acao in comandos else "Comando: atacar"
                mensagem, espera = "Ordem enviada ao aliado.", jogo.tempo()
            elif acao == "Mudar postura":
                jogo.postura(escolher(posturas, "Posturas"))
                mensagem, espera = "Postura alterada.", jogo.tempo()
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
                    mensagem, espera = "Fabricou " + jogo.craftar(receita), 12
                else:
                    mensagem, espera = jogo.agir(inimigo, acao, mods)
            print(mensagem)
        except ValueError as erro:
            print(erro)
            fila.agendar("jogador", 0)
            continue
        for chave, buff in list(p.get("buffs", {}).items()):
            buff["turnos"] -= 1
            if buff["turnos"] <= 0:
                del p["buffs"][chave]
        fila.agendar("jogador", espera)
        print(f"Você poderá agir novamente em {espera} unidades de tempo.")
    if p["hp"] > 0:
        print("Vitória! Recompensa:", jogo.vitoria(), "| 35 EXP")
    else:
        print("Derrota. Você retorna ao acampamento.")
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

def distribuir_status(jogo):
    from personagens.atributos import ATRIBUTOS
    while jogo.p.get("pontos_status", 0) > 0:
        print("Pontos disponíveis:", jogo.p["pontos_status"])
        op = escolher(list(ATRIBUTOS) + ["Voltar"], "Distribuir um ponto")
        if op == "Voltar":
            return
        jogo.distribuir({op: 1})
    print("Todos os pontos foram distribuídos.")
