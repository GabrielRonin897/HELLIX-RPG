import random
import unittest
from sistemas.jogo import Jogo
from habilidades.habilidade import CLASSES
from inventario.item import ITENS, SLOTS
from habilidades.livros import LIVROS
from habilidades.magia import MAGIAS

class TesteJogo(unittest.TestCase):
    def test_classes(self):
        for classe in CLASSES:
            jogo = Jogo("Teste", classe, random.Random(1))
            inimigo = jogo.inimigo()
            jogo.agir(inimigo, jogo.acoes()[1])
            self.assertGreaterEqual(inimigo["hp"], 0)

    def test_livro_postura(self):
        jogo = Jogo("Teste", "Guerreiro")
        for _ in range(4):
            jogo.ler("Manual do guerreiro")
        jogo.postura("Avanço")
        self.assertIn("Ruptura", jogo.acoes())
        jogo.postura("Guarda")
        self.assertNotIn("Ruptura", jogo.acoes())
        with self.assertRaises(ValueError):
            jogo.ler("Grimório de fogo")

    def test_modificadores(self):
        jogo = Jogo("Teste", "Mago", random.Random(2))
        for _ in range(4):
            jogo.ler("Grimório de fogo")
        alvo = jogo.inimigo()
        jogo.agir(alvo, "Chama arcana", ["Potência", "Economia"])
        self.assertEqual(jogo.p["mp"], jogo.maximos()[1]-6)
        with self.assertRaises(ValueError):
            jogo.agir(alvo, "Chama arcana", ["Potência", "Potência"])

    def test_equipamento_craft(self):
        jogo = Jogo("Teste", "Artífice")
        jogo.equipar("Elmo", "capacete")
        jogo.equipar("Talismã lúcido", "talisma4")
        self.assertEqual(jogo.craftar(), "Elmo")
        with self.assertRaises(ValueError):
            jogo.equipar("Elmo", "arma")

    def test_progresso(self):
        jogo = Jogo("Teste", "Domador")
        jogo.agir(jogo.inimigo(), "Comando: atacar")
        jogo.ganhar_exp(100)
        self.assertEqual(jogo.p["nivel"], 2)
        self.assertEqual(jogo.p["hp"], jogo.maximos()[0])

if __name__ == "__main__":
    unittest.main()

class TesteSave(unittest.TestCase):
    def test_gravar_carregar(self):
        from tempfile import TemporaryDirectory
        from pathlib import Path
        with TemporaryDirectory() as pasta:
            caminho = Path(pasta) / "partida.json"
            jogo = Jogo("Arthur", "Mago")
            jogo.ler("Grimório de fogo")
            jogo.salvar(caminho)
            recuperado = Jogo.carregar(caminho)
            self.assertEqual(jogo.p, recuperado.p)

class TesteIniciativaStatus(unittest.TestCase):
    def test_tempos_independentes(self):
        from sistemas.iniciativa import Iniciativa, duracao
        fila = Iniciativa(["jogador", "inimigo", "aliado"])
        self.assertEqual(fila.proximo(), "jogador")
        fila.agendar("jogador", duracao(20))
        self.assertEqual(fila.proximo(), "aliado")
        fila.agendar("aliado", duracao(30))
        self.assertEqual(fila.proximo(), "inimigo")
        fila.agendar("inimigo", duracao(10))
        self.assertEqual(fila.proximo(), "aliado")
        self.assertEqual(fila.agora, 5)
        self.assertEqual(fila.proximo(), "jogador")
        self.assertEqual(fila.agora, 10)

    def test_pontos_por_nivel(self):
        jogo = Jogo("Arthur", "Guerreiro")
        antes = jogo.p["atributos"].copy()
        jogo.ganhar_exp(300)
        self.assertEqual(jogo.p["nivel"], 3)
        self.assertEqual(jogo.p["pontos_status"], 8)
        self.assertEqual(jogo.p["atributos"], antes)
        jogo.distribuir({"agilidade": 6, "forca": 2})
        self.assertEqual(jogo.p["pontos_status"], 0)
        self.assertEqual(jogo.p["atributos"]["agilidade"], antes["agilidade"] + 6)
        with self.assertRaises(ValueError):
            jogo.distribuir({"forca": 1})

    def test_distribuicao_atomica(self):
        jogo = Jogo("Arthur", "Mago")
        jogo.ganhar_exp(100)
        antes = jogo.p["atributos"].copy()
        with self.assertRaises(ValueError):
            jogo.distribuir({"forca": 1, "inexistente": 1})
        self.assertEqual(jogo.p["atributos"], antes)
        self.assertEqual(jogo.p["pontos_status"], 4)
