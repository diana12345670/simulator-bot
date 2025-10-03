# Kaori - Stumble Guys Tournament Bot

## Overview

Kaori is a Discord bot built with Python (discord.py 2.6+) for organizing Stumble Guys tournaments. The bot manages tournament creation, player registration, bracket generation, match progression, and maintains a ranking system with champion history. It uses PostgreSQL for persistent data storage and is designed to be deployed on Railway.

## Recent Changes

### October 03, 2025 (Latest)
- ✅ **Removed database.py module** - PostgreSQL functions integrated directly into main.py using db_pool
- ✅ **Replaced /vitoria command with victory buttons** - Tournament creator clicks buttons in match channels to select winners
- ✅ **Implemented persistent button system** - Buttons survive bot restarts via message_id storage and view re-registration
- ✅ **Added creator-only authorization** - Only the tournament creator can click victory buttons
- ✅ **Added message_id column to partidas table** - Enables button persistence across restarts
- ✅ All cogs updated to use self.bot.db_pool for database operations
- ✅ Bot tested and confirmed working with persistent victory buttons

### October 03, 2025 (Earlier)
- ✅ Implemented complete bot system with all requested features
- ✅ Added support for 1v1, 2v2, and 3v3 tournament modes
- ✅ Fixed 3v3 compatibility by adding 6 and 12 player options
- ✅ Implemented automatic bracket generation and match progression
- ✅ Added private channel creation per match
- ✅ Implemented ranking system with points per victory
- ✅ Added champion history tracking
- ✅ Bot tested and running successfully with PostgreSQL
- ✅ Updated environment to use TOKEN instead of DISCORD_TOKEN for Railway compatibility

## User Preferences

Preferred communication style: Simple, everyday language.

## System Architecture

### Core Architecture Pattern
- **Cog-based modular design**: Functionality is split into separate cogs (copinha.py, ranking.py, historico.py) for tournament management, ranking display, and champion history
- **Event-driven interaction**: Uses Discord's interaction system with slash commands and button views for tournament registration
- **Async/await pattern**: All database and Discord operations use asynchronous programming for non-blocking execution

### Frontend (Discord Interface)
- **Slash commands**: All user interactions are through Discord's native slash commands using `discord.app_commands`
- **Interactive components**: Tournament registration uses persistent Discord UI views with "Entrar" (Join) and "Sair" (Leave) buttons
- **Dynamic embeds**: Real-time updates to tournament status, player lists, and match information through embed updates
- **Temporary channels**: Creates private text channels per match that are visible only to participants and admins

### Backend Architecture
- **Database integration**: PostgreSQL operations integrated directly in main.py via asyncpg connection pool (bot.db_pool)
- **State management**: Tournament state tracked in database with separate tables for tournaments, players, ranking, and champions
- **Permission system**: Admin-only commands and creator-only victory buttons enforced through Discord permission checks
- **Validation logic**: Mode and player count validation (1v1, 2v2, 3v3 with 4-16 players in compatible combinations)
- **Persistent UI components**: Victory buttons survive restarts via message_id storage and view re-registration on startup

### Tournament Flow Logic
1. **Creation phase**: Admin creates tournament with map, mode, and player count (creator_id stored)
2. **Registration phase**: Players join via button clicks until capacity reached
3. **Bracket generation**: Automatic random bracket creation based on mode (teams formed for 2v2/3v3)
4. **Match progression**: Tournament creator clicks "Time A Venceu" or "Time B Venceu" buttons in match channels
5. **Button persistence**: message_id stored per match, views re-registered on bot restart for seamless recovery
6. **Channel lifecycle**: Match channels created per round, deleted when complete
7. **Point attribution**: Winners receive +1 point per match won

### Data Storage Design
- **PostgreSQL tables**:
  - `ranking`: Tracks player points (jogador_id, jogador_nome, pontos)
  - `campeoes`: Champion history with timestamps (jogador_id, jogador_nome, mapa, modo, data)
  - `torneios`: Tournament metadata (guild_id, mapa, modo, max_jogadores, criador_id, message_id)
  - `torneio_jogadores`: Tournament participants (torneio_id, jogador_id, jogador_nome, eliminado)
  - `partidas`: Match data (torneio_id, rodada, time_a, time_b, vencedor, canal_id, message_id, finalizada)

- **Connection pooling**: Uses asyncpg pool (1-10 connections) via bot.db_pool for efficient concurrent database access
- **Schema initialization**: Tables auto-created on bot startup via main.py create_tables() method
- **Button persistence**: message_id column in partidas enables victory button recovery after bot restarts

### Authentication & Authorization
- **Discord OAuth**: Bot authentication handled through Discord token (environment variable TOKEN)
- **Role-based access**: Admin commands restricted via Discord permission decorators
- **Creator authorization**: Victory buttons enforce creator-only access via criador_id database checks
- **Channel permissions**: Match channels use Discord's permission overwrites to limit visibility to participants and admins

## External Dependencies

### Discord Integration
- **discord.py 2.3+**: Primary framework for Discord bot functionality
- **Slash commands**: Uses `discord.app_commands` for modern command interface
- **Intents**: Requires `message_content` and `members` intents enabled

### Database
- **PostgreSQL**: Primary data store accessed via DATABASE_URL environment variable
- **asyncpg**: Async PostgreSQL driver for database operations
- **Connection string format**: Standard PostgreSQL URL format expected

### Deployment Platform
- **Railway**: Target deployment platform
- **Environment variables**: 
  - `DATABASE_URL`: PostgreSQL connection string (required)
  - Discord bot token (via .env for local, Railway secrets for production)

### Python Dependencies
- **python-dotenv**: Environment variable management for local development
- **asyncio**: Built-in async runtime for concurrent operations

### Map Configuration
- **Static map list**: Predefined maps (Bombardment, Lava Rush, Space Race, Jungle Roll, Pivot Push, Paint Splash, Honey Drop, Tile Fall, Rocket Rumble) stored as constant in copinha.py