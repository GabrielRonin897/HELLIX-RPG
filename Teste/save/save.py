import json
import os
from pathlib import Path

PASTA = Path(__file__).resolve().parent
MANUAL = PASTA / "save.json"
AUTOMATICO = PASTA / "auto.json"

def salvar(dados, caminho=MANUAL):
    caminho = Path(caminho)
    temporario = caminho.with_suffix(caminho.suffix + ".tmp")
    temporario.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(temporario, caminho)

def carregar(caminho):
    dados = json.loads(Path(caminho).read_text(encoding="utf-8"))
    if not isinstance(dados, dict) or not all(k in dados for k in ("nome", "classe", "atributos", "equipamento")):
        raise ValueError("Arquivo de partida inválido ou vazio.")
    return dados

def disponiveis():
    return [(nome, caminho) for nome, caminho in (("Automático", AUTOMATICO), ("Manual", MANUAL))
            if caminho.exists() and caminho.read_text(encoding="utf-8").strip() not in ("", "null")]
