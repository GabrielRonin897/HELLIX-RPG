# HELLIX RPG — modelo modular

Execute nesta pasta com `python3 main.py` (ou `python main.py` no Windows). Usa apenas a biblioteca padrão do Python 3.

## Organização

- `main.py` abre os menus e coordena a partida.
- `personagens/` guarda o personagem e os atributos.
- `habilidades/` reúne classes, posturas, técnicas, magias, modificadores e livros.
- `inventario/` define itens, espaços, equipamentos e fabricação.
- `sistemas/` contém combate, exploração, menus e a composição das regras.
- `save/save.py` lê e grava partidas. `save/save.json` é o espaço manual e `save/auto.json` é criado automaticamente.
- `jogo.py` continua disponível como entrada alternativa.

O salvamento automático acontece no acampamento após cada ação, inclusive ao terminar um encontro. Se o jogo fechar durante o combate, carregue o último ponto no acampamento. O salvamento manual é separado e pode ser escolhido no menu de carregamento. Uma nova partida substitui o salvamento automático.

Os valores e habilidades são exemplos para ajustar. As dez classes, equipamentos, posturas, técnicas, magias, modificadores, livros, comandos, fabricação e iniciativa estão disponíveis para experimentar. Multiplayer e especializações ficam para depois.

Execute os testes com `python3 -m unittest -v teste_jogo`.

## Iniciativa e pontos de status

Cada participante tem seu próprio instante de ação. Após agir, ele espera
`max(2, 20 - agilidade // 2)` unidades de tempo. Inimigos e aliados usam
sua própria agilidade. Ordens enviadas ao aliado são executadas na vez dele.

Cada nível concede 4 pontos de status. No acampamento, escolha
**Distribuir status** para investir os pontos nos atributos desejados.
Pontos não gastos permanecem no save.
