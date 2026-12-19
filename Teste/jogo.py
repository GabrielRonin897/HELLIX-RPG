"""Compatibilidade com o ponto de entrada anterior."""
from sistemas.jogo import Jogo
from main import principal

if __name__ == "__main__":
    try:
        principal()
    except (EOFError, KeyboardInterrupt):
        print("Partida encerrada.")
