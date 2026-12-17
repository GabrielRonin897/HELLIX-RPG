
#!/bin/bash

echo "================================"
echo "       ATUALIZAR RPG"
echo "================================"

# Verifica alteracoes
if [ -z "$(git status --porcelain)" ]; then
    echo "Nenhuma alteracao encontrada."
    read -p "Pressione ENTER para sair..."
    exit 0
fi

# Mostra o que mudou
echo ""
echo "Arquivos modificados:"
git status --short

# Adiciona tudo
git add .

# Cria atualizacao automatica
git commit -m "Atualizacao automatica: $(date '+%d/%m/%Y %H:%M')"

# Envia para GitHub
git push

echo ""
echo "Atualizacao finalizada!"
read -p "Pressione ENTER para sair..."
