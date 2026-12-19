from habilidades.livros import LIVROS
from habilidades.habilidade import POSTURAS

class Estudos:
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
