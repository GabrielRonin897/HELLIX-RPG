from habilidades.habilidade import CLASSES, POSTURAS
from personagens.atributos import ATRIBUTOS
from sistemas.jogo import Jogo
from sistemas.menu import escolher
from sistemas.exploracao import combate, inventario, biblioteca, distribuir_status
from save.save import MANUAL, AUTOMATICO, disponiveis

def principal():
    saves = disponiveis()
    inicio = escolher(["Nova partida"] + (["Carregar"] if saves else []) + ["Sair"], "HELLIX RPG")
    if inicio == "Sair":
        return
    if inicio == "Carregar":
        nome_save = escolher([nome for nome, _ in saves], "Partidas")
        caminho = dict(saves)[nome_save]
        try:
            jogo = Jogo.carregar(caminho)
        except (ValueError, OSError) as erro:
            print("Não foi possível carregar:", erro)
            return
    else:
        nome = input("Nome do personagem: ").strip() or "Aventureiro"
        jogo = Jogo(nome, escolher(list(CLASSES), "Classe"))
    jogo.salvar(AUTOMATICO)
    while True:
        p = jogo.p
        print(f"\n{p['nome']} — {p['classe']} | Nível {p['nivel']} | EXP {p['exp']}")
        print(f"HP {p['hp']} | MP {p['mp']} | VG {p['vg']}")
        opcoes = ["Explorar", "Inventário", "Ler livro", "Postura", "Status",
                  "Descansar", "Salvar", "Sair"]
        if p.get("pontos_status", 0):
            opcoes.insert(0, "Distribuir status")
        if p["classe"] in ("Artífice", "Domador"):
            opcoes.append("Escolher aliado")
        op = escolher(opcoes, "Acampamento")
        if op == "Distribuir status":
            distribuir_status(jogo)
        elif op == "Explorar":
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
            print("Pontos disponíveis:", p.get("pontos_status", 0))
            print("Atributos:", {a: jogo.atributo(a) for a in ATRIBUTOS})
            print("Ações:", jogo.acoes(), "| Desbloqueios:", p["desbloqueios"], "| Postura:", p["postura"])
        elif op == "Descansar":
            jogo.descansar()
            p["buffs"] = {}
            print("Recursos recuperados.")
        elif op == "Salvar":
            jogo.salvar(MANUAL)
            print("Partida salva.")
        else:
            jogo.salvar(AUTOMATICO)
            return
        jogo.salvar(AUTOMATICO)

if __name__ == "__main__":
    try:
        principal()
    except (EOFError, KeyboardInterrupt):
        print("\nPartida encerrada. O último ponto automático foi preservado.")
