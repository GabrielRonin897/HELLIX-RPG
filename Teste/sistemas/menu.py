def escolher(opcoes, titulo="Escolha"):
    print("\n" + titulo)
    for i, opcao in enumerate(opcoes, 1):
        print(f"{i}. {opcao}")
    while True:
        resposta = input("> ").strip()
        if resposta.isdigit() and 1 <= int(resposta) <= len(opcoes):
            return opcoes[int(resposta)-1]
        print("Escolha um número da lista.")
