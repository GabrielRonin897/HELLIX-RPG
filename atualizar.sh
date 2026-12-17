
#!/bin/bash

echo "================================"
echo "       ATUALIZAR RPG"
echo "================================"

# Verifica se existem alterações
if [ -z "$(git status --porcelain)" ]; then
    echo "Nenhuma alteracao encontrada."
    read -p "Pressione ENTER para sair..."
    exit 0
fi

# Solicita uma descrição
echo ""
read -p "Descricao da atualizacao: " mensagem

if [ -z "$mensagem" ]; then
    mensagem="Atualizacao do projeto"
fi

# Adiciona arquivos
git add .

# Registra alteracoes
git commit -m "$mensagem"

# Envia para GitHub
git push

echo ""
echo "Atualizacao finalizada!"
read -p "Pressione ENTER para sair..."
