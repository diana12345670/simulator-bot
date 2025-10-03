# 🏆 Kaori - Bot de Torneios de Stumble Guys

Bot de Discord em Python para organizar torneios de Stumble Guys com sistema de ranking e histórico de campeões.

## 🚀 Funcionalidades

### Comandos Disponíveis

- **`/copinha`** - Inicia um novo torneio (apenas admins)
  - Escolha o mapa, modo (1v1, 2v2, 3v3) e número de jogadores (4, 6, 8, 12 ou 16)
  - Número de jogadores deve ser compatível com o modo escolhido
  - Sistema de inscrições com botões "Entrar" e "Sair"
  - Sorteio automático quando as vagas são preenchidas

- **`/vitoria`** - Reporta o vencedor de uma partida
  - Mencione o jogador ou membro do time vencedor
  - Sistema avança automaticamente para próxima rodada
  - Anuncia o campeão ao final

- **`/ranking`** - Mostra o top 10 do ranking geral
  - Vencedores ganham +1 ponto por partida vencida

- **`/meuspontos`** - Mostra seus pontos pessoais

- **`/campeoes`** - Histórico dos últimos campeões

## 🎮 Como Funciona

1. **Criar Torneio**: Admin usa `/copinha` com mapa, modo e número de jogadores
2. **Inscrições**: Jogadores clicam em "Entrar" para participar
3. **Sorteio**: Quando lotado, o bot sorteia os confrontos automaticamente
4. **Canais**: Para cada partida, um canal privado é criado com apenas os jogadores e admins
5. **Resultados**: Use `/vitoria` mencionando o vencedor
6. **Próximas Rodadas**: Vencedores avançam automaticamente até ter um campeão
7. **Pontuação**: Vencedores recebem pontos no ranking

### Combinações Válidas de Modo e Jogadores

- **1v1**: 4, 6, 8, 12 ou 16 jogadores
- **2v2**: 4, 6, 8, 12 ou 16 jogadores (em duplas)
- **3v3**: 6 ou 12 jogadores (em trios)

## 📦 Configuração no Railway

### 1. Criar Projeto no Railway

1. Acesse [Railway](https://railway.app/)
2. Crie um novo projeto
3. Adicione um serviço PostgreSQL
4. Copie a `DATABASE_URL` do PostgreSQL

### 2. Adicionar o Bot

1. Crie um novo serviço no Railway
2. Conecte seu repositório GitHub
3. Configure as variáveis de ambiente:
   - `TOKEN` - Token do bot do Discord
   - `DATABASE_URL` - URL do PostgreSQL (Railway fornece automaticamente)

### 3. Configurar o Bot no Discord

1. Acesse [Discord Developer Portal](https://discord.com/developers/applications)
2. Crie uma nova aplicação
3. Vá em "Bot" e crie o bot
4. **IMPORTANTE**: Ative os Privileged Gateway Intents:
   - ✅ PRESENCE INTENT
   - ✅ SERVER MEMBERS INTENT
   - ✅ MESSAGE CONTENT INTENT
5. Copie o token do bot e adicione como `TOKEN` no Railway
6. Em "OAuth2" → "URL Generator":
   - Selecione `bot` e `applications.commands`
   - Permissions: Administrator (ou permissions específicas)
   - Use a URL gerada para adicionar o bot ao seu servidor

## 🗺️ Mapas Disponíveis

- Bombardment
- Lava Rush
- Space Race
- Jungle Roll
- Pivot Push
- Paint Splash
- Honey Drop
- Tile Fall
- Rocket Rumble

## 🏗️ Estrutura do Projeto

```
.
├── main.py              # Arquivo principal do bot
├── database.py          # Gerenciamento do PostgreSQL
├── cogs/
│   ├── copinha.py      # Sistema de torneios
│   ├── ranking.py      # Sistema de ranking
│   └── historico.py    # Histórico de campeões
└── .env.example        # Exemplo de variáveis de ambiente
```

## 🛠️ Dependências

- discord.py 2.6+
- asyncpg
- python-dotenv

## 📝 Notas

- O bot usa PostgreSQL para persistir dados
- Canais de partidas são deletados automaticamente após o resultado
- Cada torneio é independente e pode ter configurações diferentes
- Sistema de pontuação: +1 ponto por vitória (para cada membro do time vencedor)
