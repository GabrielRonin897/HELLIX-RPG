from personagens.personagem import Personagem
from inventario.inventario import Inventario
from habilidades.estudos import Estudos
from sistemas.combate import Combate
from save.save import salvar, carregar

class Jogo(Personagem, Inventario, Estudos, Combate):
    def salvar(self, caminho):
        salvar(self.p, caminho)

    @classmethod
    def carregar(cls, caminho):
        dados = carregar(caminho)
        jogo = cls(dados["nome"], dados["classe"])
        dados.setdefault("pontos_status", 0)
        jogo.p = dados
        return jogo
