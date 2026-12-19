# HELLIX RPG — modelo de teste

RPG de texto para um jogador, feito com a biblioteca padrão do Python 3.

## Jogar

Dentro desta pasta, execute `python3 jogo.py`. No Windows, use `python jogo.py` se necessário. Escolha uma classe, leia livros no acampamento, equipe itens e explore. O menu permite descansar e salvar em `partida.json` nesta pasta. Uma nova gravação substitui a partida anterior.

## Experimentar as mecânicas

- As dez classes começam com atributos e ações próprias. Artífice e Domador escolhem aliados e dão ordens de ataque, defesa e recuperação. O Artífice fabrica itens com sucata durante o combate.
- Constituição aumenta HP e VG. Inteligência aumenta MP e efeitos mágicos. Destreza influencia precisão e ataques leves e médios. Força melhora ataques médios e pesados. Fé melhora efeitos ligados à fé. Carisma fortalece comandos e canções. Sorte influencia críticos, bloqueio, esquiva e saque. Agilidade reduz o tempo até a próxima ação e aumenta a esquiva.
- Os 11 espaços de equipamento incluem arma, capacete, peitoral, calça, bota, quatro talismãs, arma secundária e anel.
- Técnicas consomem vigor. Posturas concedem bônus e algumas liberam técnicas específicas enquanto estiverem ativas. Magias consomem mana e podem atacar, curar, fortalecer ou enfraquecer.
- Modificadores positivos e negativos alteram o efeito, o custo ou a demora das magias. O saldo máximo é 2. Os livros liberam recompensas em 25%, 60% e 100% de leitura.
- Vitórias dão experiência e itens. A iniciativa usa o tempo de cada ação e permite que um combatente aja mais vezes quando for mais rápido.

## Estudar o código

`jogo.py` reúne os dados das classes, itens, livros e habilidades no início. A classe `Jogo` contém as regras. As funções seguintes cuidam dos menus. Execute `python3 -m unittest -v teste_jogo` para verificar as regras básicas.

Os números, nomes de habilidades e receitas são exemplos para experimentar e ajustar. Especializações e multiplayer ficam para uma etapa futura.
