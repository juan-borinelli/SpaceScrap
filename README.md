# 🚀 Space Scrap — Jogo de Nave com Gravidade

Jogo de nave 2D desenvolvido em Python com o framework **Pyxel**, onde o jogador pilota uma nave ao redor de uma estrela com gravidade real, coletando mercadorias espalhadas pelo espaço antes que sejam engolidas pela estrela.

## 📋 Sobre o Projeto

O jogador controla uma nave que orbita uma estrela central. A estrela exerce gravidade tanto sobre a nave quanto sobre as mercadorias flutuantes — o que exige que o jogador gerencie aceleração e direção enquanto evita colidir com a estrela ou com as bordas da tela. As mercadorias têm valores variados: algumas somam pontos, outras subtraem. O objetivo é maximizar a pontuação sobrevivendo o máximo possível.

## ✨ Funcionalidades

- **Física de gravidade** — a estrela central atrai a nave e as mercadorias com vetores de força calculados em tempo real
- **Nave com rotação e aceleração** — controle direcional com inércia; a nave não para instantaneamente
- **Sistema de mercadorias** com 7 tipos de valor (+10, +20, +40, +80, −10, −30, −50), geradas com distribuição ponderada
- **Mercadorias dinâmicas** — cada item orbita a estrela por conta própria e é destruído ao ser engolido por ela
- **Sistema de vidas** com animação de explosão ao colidir com a estrela ou com as bordas
- **Tela de Game Over** com pontuação final e opção de reinício
- **Ícones de vida** exibidos em miniatura da nave no HUD

## 🎮 Controles

| Tecla | Ação |
|-------|------|
| W / ↑ | Acelerar |
| S / ↓ | Desacelerar |
| A / ← | Girar à esquerda |
| D / → | Girar à direita |
| R | Reiniciar (após Game Over) |

## 💎 Mercadorias

| Valor | Cor | Frequência |
|-------|-----|-----------|
| +80 pontos | Rosa (PINK) | Rara |
| +40 pontos | Pêssego (PEACH) | Incomum |
| +20 pontos | Verde-limão (LIME) | Comum |
| +10 pontos | Ciano (CYAN) | Comum |
| −10 pontos | Azul escuro (DARK_BLUE) | Comum |
| −30 pontos | Laranja (ORANGE) | Incomum |
| −50 pontos | Vermelho (RED) | Rara |

## 🛠️ Tecnologias

- Python 3
- [Pyxel](https://github.com/kitao/pyxel) — engine retro para jogos 2D em Python

## ▶️ Como Executar

**Pré-requisitos:** Python 3 instalado.

```bash
# Clone o repositório
git clone https://github.com/juan-borinelli/SpaceScrap.git
cd SpaceScrap

# Instale a dependência
pip install pyxel

# Execute o jogo
python main.py
```

> ⚠️ O arquivo `my_resource.pyxres` (sprites e recursos visuais) deve estar na mesma pasta que `main.py` para o jogo funcionar.

## 📁 Estrutura do Projeto

```
SpaceScrap/
├── main.py             # Código principal: lógica, física e engine do jogo
└── my_resource.pyxres  # Recursos visuais (sprites da nave e da estrela)
```

## ⚙️ Arquitetura do Código

O projeto é organizado em três camadas bem definidas:

**Dados (dataclasses)**
- `Ship` — estado da nave (posição, rotação, aceleração, vidas, pontos, explosão)
- `Merch` — estado de cada mercadoria (posição, velocidade, valor em pontos)

**Física e lógica (funções puras)**
- `gravity_vector` — calcula o vetor gravitacional da estrela sobre qualquer ponto
- `move_ship` / `move_scrap` — aplica física de movimento com gravidade e amortecimento
- `check_collisions` / `check_scrap_collision` — detecta colisões por distância euclidiana entre raios
- `spawn_scrap` / `select_points` — geração de mercadorias com seleção ponderada aleatória

**Engine (classe App)**
- `update` — loop de atualização de estado a cada frame
- `draw` — renderização de todos os elementos na tela
- `processa_teclado` — captura de entrada e tradução para ações da nave

## 📚 Conceitos Aplicados

- Física 2D: vetores de força, velocidade, aceleração e amortecimento (damping)
- Detecção de colisão por distância euclidiana (círculo × círculo)
- Geração procedural com seleção ponderada aleatória
- Arquitetura de game loop (update → draw)
- Animação de explosão baseada em timer por frames
- Uso de dataclasses para modelagem de entidades do jogo

---

Desenvolvido por [Juan Borinelli](https://github.com/juan-borinelli)
# SpaceScrap
