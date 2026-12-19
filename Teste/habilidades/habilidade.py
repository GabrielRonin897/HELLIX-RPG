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

POSTURAS = {
    "Guarda": {"buff": "defesa", "valor": 3, "desbloqueia": None},
    "Avanço": {"buff": "dano", "valor": 2, "desbloqueia": "Ruptura"},
}
