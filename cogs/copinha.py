import discord
from discord import app_commands
from discord.ext import commands
import random
from typing import List, Dict
from datetime import datetime

MAPAS = [
    "block dash",
    "Lava Rush", 
    "super slide",
    "o bygod é gay",

]

class VitoriaView(discord.ui.View):
    def __init__(self, cog, partida_id: int = None):
        super().__init__(timeout=None)
        self.cog = cog
        self.partida_id = partida_id
        
        if partida_id is not None:
            button_a = discord.ui.Button(
                label="Time A Venceu",
                style=discord.ButtonStyle.green,
                custom_id=f"vitoria_time_a:{partida_id}"
            )
            button_a.callback = self.time_a_callback
            
            button_b = discord.ui.Button(
                label="Time B Venceu",
                style=discord.ButtonStyle.blurple,
                custom_id=f"vitoria_time_b:{partida_id}"
            )
            button_b.callback = self.time_b_callback
            
            self.add_item(button_a)
            self.add_item(button_b)
    
    def _extract_partida_id(self, custom_id: str) -> int:
        return int(custom_id.split(':')[1])
    
    async def time_a_callback(self, interaction: discord.Interaction):
        partida_id = self._extract_partida_id(interaction.data['custom_id'])
        
        async with self.cog.bot.db_pool.acquire() as conn:
            partida = await conn.fetchrow('''
                SELECT p.*, t.criador_id 
                FROM partidas p
                JOIN torneios t ON p.torneio_id = t.id
                WHERE p.id = $1
            ''', partida_id)
            
            if not partida:
                await interaction.response.send_message("❌ Partida não encontrada!", ephemeral=True)
                return
            
            if interaction.user.id != partida['criador_id']:
                await interaction.response.send_message(
                    "❌ Apenas o criador da copa pode escolher o vencedor!",
                    ephemeral=True
                )
                return
        
        await self.cog.processar_vitoria(interaction, partida_id, partida['torneio_id'], 'A')
    
    async def time_b_callback(self, interaction: discord.Interaction):
        partida_id = self._extract_partida_id(interaction.data['custom_id'])
        
        async with self.cog.bot.db_pool.acquire() as conn:
            partida = await conn.fetchrow('''
                SELECT p.*, t.criador_id 
                FROM partidas p
                JOIN torneios t ON p.torneio_id = t.id
                WHERE p.id = $1
            ''', partida_id)
            
            if not partida:
                await interaction.response.send_message("❌ Partida não encontrada!", ephemeral=True)
                return
            
            if interaction.user.id != partida['criador_id']:
                await interaction.response.send_message(
                    "❌ Apenas o criador da copa pode escolher o vencedor!",
                    ephemeral=True
                )
                return
        
        await self.cog.processar_vitoria(interaction, partida_id, partida['torneio_id'], 'B')


class TorneioView(discord.ui.View):
    def __init__(self, cog, torneio_id: int, max_jogadores: int):
        super().__init__(timeout=None)
        self.cog = cog
        self.torneio_id = torneio_id
        self.max_jogadores = max_jogadores
        self.inscritos: List[discord.Member] = []
    
    @discord.ui.button(label="Entrar", style=discord.ButtonStyle.green, custom_id="entrar_torneio")
    async def entrar(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user in self.inscritos:
            await interaction.response.send_message("❌ Você já está inscrito!", ephemeral=True)
            return
        
        if len(self.inscritos) >= self.max_jogadores:
            await interaction.response.send_message("❌ Torneio lotado!", ephemeral=True)
            return
        
        self.inscritos.append(interaction.user)
        
        async with self.cog.bot.db_pool.acquire() as conn:
            await conn.execute('''
                INSERT INTO torneio_jogadores (torneio_id, jogador_id, jogador_nome)
                VALUES ($1, $2, $3)
            ''', self.torneio_id, interaction.user.id, str(interaction.user))
        
        embed = interaction.message.embeds[0]
        
        inscritos_text = "\n".join([f"{i+1}. {m.mention}" for i, m in enumerate(self.inscritos)])
        
        for i, field in enumerate(embed.fields):
            if field.name == "👥 Inscritos":
                embed.set_field_at(i, name="👥 Inscritos", value=inscritos_text or "Nenhum ainda", inline=False)
                break
        
        for i, field in enumerate(embed.fields):
            if field.name == "📊 Vagas":
                embed.set_field_at(i, name="📊 Vagas", value=f"{len(self.inscritos)}/{self.max_jogadores}", inline=True)
                break
        
        await interaction.message.edit(embed=embed)
        await interaction.response.send_message(f"✅ {interaction.user.mention} entrou no torneio!", ephemeral=True)
        
        if len(self.inscritos) == self.max_jogadores:
            for item in self.children:
                item.disabled = True
            await interaction.message.edit(view=self)
            
            torneio_data = await self.cog.get_torneio_data(self.torneio_id)
            
            await interaction.channel.send(
                f"🚨 Inscrições encerradas! Torneio iniciado com {len(self.inscritos)} jogadores "
                f"no modo {torneio_data['modo']}, mapa {torneio_data['mapa']}."
            )
            
            await self.cog.iniciar_sorteio(interaction.channel, self.torneio_id, torneio_data)
    
    @discord.ui.button(label="Sair", style=discord.ButtonStyle.red, custom_id="sair_torneio")
    async def sair(self, interaction: discord.Interaction, button: discord.ui.Button):
        if interaction.user not in self.inscritos:
            await interaction.response.send_message("❌ Você não está inscrito!", ephemeral=True)
            return
        
        self.inscritos.remove(interaction.user)
        
        async with self.cog.bot.db_pool.acquire() as conn:
            await conn.execute('''
                DELETE FROM torneio_jogadores 
                WHERE torneio_id = $1 AND jogador_id = $2
            ''', self.torneio_id, interaction.user.id)
        
        embed = interaction.message.embeds[0]
        
        inscritos_text = "\n".join([f"{i+1}. {m.mention}" for i, m in enumerate(self.inscritos)])
        
        for i, field in enumerate(embed.fields):
            if field.name == "👥 Inscritos":
                embed.set_field_at(i, name="👥 Inscritos", value=inscritos_text or "Nenhum ainda", inline=False)
                break
        
        for i, field in enumerate(embed.fields):
            if field.name == "📊 Vagas":
                embed.set_field_at(i, name="📊 Vagas", value=f"{len(self.inscritos)}/{self.max_jogadores}", inline=True)
                break
        
        await interaction.message.edit(embed=embed)
        await interaction.response.send_message(f"✅ {interaction.user.mention} saiu do torneio!", ephemeral=True)


class Copinha(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.torneios_ativos: Dict[int, TorneioView] = {}
        self.bot.loop.create_task(self.registrar_views_persistentes())
    
    async def registrar_views_persistentes(self):
        await self.bot.wait_until_ready()
        
        async with self.bot.db_pool.acquire() as conn:
            partidas_ativas = await conn.fetch('''
                SELECT id, message_id FROM partidas WHERE finalizada = FALSE AND message_id IS NOT NULL
            ''')
            
            for partida in partidas_ativas:
                view = VitoriaView(self, partida['id'])
                self.bot.add_view(view, message_id=partida['message_id'])
    
    async def get_torneio_data(self, torneio_id: int):
        async with self.bot.db_pool.acquire() as conn:
            return await conn.fetchrow('''
                SELECT * FROM torneios WHERE id = $1
            ''', torneio_id)
    
    async def get_jogadores_torneio(self, torneio_id: int):
        async with self.bot.db_pool.acquire() as conn:
            return await conn.fetch('''
                SELECT jogador_id, jogador_nome 
                FROM torneio_jogadores 
                WHERE torneio_id = $1 AND eliminado = FALSE
            ''', torneio_id)
    
    async def processar_vitoria(self, interaction: discord.Interaction, partida_id: int, torneio_id: int, vencedor_time: str):
        async with self.bot.db_pool.acquire() as conn:
            partida = await conn.fetchrow('''
                SELECT * FROM partidas WHERE id = $1
            ''', partida_id)
            
            if not partida or partida['finalizada']:
                await interaction.response.send_message(
                    "❌ Esta partida já foi finalizada!",
                    ephemeral=True
                )
                return
            
            torneio = await conn.fetchrow('''
                SELECT * FROM torneios WHERE id = $1
            ''', torneio_id)
            
            modo = torneio['modo']
            team_size = int(modo[0])
            
            time_a_ids = [int(x) for x in partida['time_a'].split(',')]
            time_b_ids = [int(x) for x in partida['time_b'].split(',')]
            
            if vencedor_time == 'A':
                vencedores_ids = time_a_ids
                perdedores_ids = time_b_ids
            else:
                vencedores_ids = time_b_ids
                perdedores_ids = time_a_ids
            
            await conn.execute('''
                UPDATE partidas SET vencedor = $1, finalizada = TRUE WHERE id = $2
            ''', vencedor_time, partida_id)
            
            for jogador_id in perdedores_ids:
                await conn.execute('''
                    UPDATE torneio_jogadores 
                    SET eliminado = TRUE 
                    WHERE torneio_id = $1 AND jogador_id = $2
                ''', torneio_id, jogador_id)
            
            for jogador_id in vencedores_ids:
                jogador = interaction.guild.get_member(jogador_id)
                if jogador:
                    await self.bot.add_or_update_ranking(jogador_id, str(jogador), 1)
            
            await interaction.response.send_message(
                f"✅ Time {vencedor_time} venceu a partida! Parabéns aos vencedores!"
            )
            
            jogadores_restantes = await conn.fetch('''
                SELECT jogador_id, jogador_nome 
                FROM torneio_jogadores 
                WHERE torneio_id = $1 AND eliminado = FALSE
            ''', torneio_id)
            
            if len(jogadores_restantes) == team_size:
                campeoes = [dict(j) for j in jogadores_restantes]
                
                if team_size == 1:
                    campeao = campeoes[0]
                    await interaction.channel.send(
                        f"🏆 **Campeão da Copinha!**\n"
                        f"**Vencedor:** <@{campeao['jogador_id']}>\n"
                        f"**Mapa:** {torneio['mapa']}\n"
                        f"**Modo:** {torneio['modo']}"
                    )
                    
                    await self.bot.add_campeao(
                        campeao['jogador_id'],
                        campeao['jogador_nome'],
                        torneio['mapa'],
                        torneio['modo']
                    )
                else:
                    campeoes_text = ", ".join([f"<@{c['jogador_id']}>" for c in campeoes])
                    await interaction.channel.send(
                        f"🏆 **Campeões da Copinha!**\n"
                        f"**Vencedores:** {campeoes_text}\n"
                        f"**Mapa:** {torneio['mapa']}\n"
                        f"**Modo:** {torneio['modo']}"
                    )
                    
                    for campeao in campeoes:
                        await self.bot.add_campeao(
                            campeao['jogador_id'],
                            campeao['jogador_nome'],
                            torneio['mapa'],
                            torneio['modo']
                        )
                
                await conn.execute('''
                    UPDATE torneios SET status = 'finalizado' WHERE id = $1
                ''', torneio_id)
                
                await interaction.channel.delete()
            else:
                partidas_rodada = await conn.fetch('''
                    SELECT * FROM partidas 
                    WHERE torneio_id = $1 AND rodada = $2 AND finalizada = FALSE
                ''', torneio_id, partida['rodada'])
                
                if len(partidas_rodada) == 0:
                    proxima_rodada = partida['rodada'] + 1
                    
                    await conn.execute('''
                        UPDATE torneios SET rodada = $1 WHERE id = $2
                    ''', proxima_rodada, torneio_id)
                    
                    if interaction.guild:
                        await self.criar_proxima_rodada(
                            interaction.guild,
                            torneio_id,
                            proxima_rodada,
                            torneio
                        )
                    
                    await interaction.channel.delete()
    
    async def iniciar_sorteio(self, channel: discord.TextChannel, torneio_id: int, torneio_data):
        modo = torneio_data['modo']
        jogadores_db = await self.get_jogadores_torneio(torneio_id)
        jogadores = [dict(j) for j in jogadores_db]
        random.shuffle(jogadores)
        
        team_size = int(modo[0])
        times = []
        
        for i in range(0, len(jogadores), team_size):
            time = jogadores[i:i+team_size]
            times.append(time)
        
        partidas = []
        for i in range(0, len(times), 2):
            if i+1 < len(times):
                partidas.append((times[i], times[i+1]))
        
        embed = discord.Embed(
            title="🎲 Sorteio Realizado!",
            description=f"**Rodada 1 - {modo}**",
            color=discord.Color.blue()
        )
        
        guild = channel.guild
        categoria = await guild.create_category(f"Copinha – Rodada 1")
        
        for idx, (time_a, time_b) in enumerate(partidas, 1):
            time_a_text = " + ".join([f"<@{j['jogador_id']}>" for j in time_a])
            time_b_text = " + ".join([f"<@{j['jogador_id']}>" for j in time_b])
            
            embed.add_field(
                name=f"⚔️ Partida {idx}",
                value=f"**Time A:** {time_a_text}\n**Time B:** {time_b_text}",
                inline=False
            )
            
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(read_messages=False),
                guild.me: discord.PermissionOverwrite(read_messages=True)
            }
            
            for jogador in time_a + time_b:
                member = guild.get_member(jogador['jogador_id'])
                if member:
                    overwrites[member] = discord.PermissionOverwrite(read_messages=True)
            
            for role in guild.roles:
                if role.permissions.administrator:
                    overwrites[role] = discord.PermissionOverwrite(read_messages=True)
            
            canal = await categoria.create_text_channel(
                name=f"partida-{idx}",
                overwrites=overwrites
            )
            
            time_a_ids = [str(j['jogador_id']) for j in time_a]
            time_b_ids = [str(j['jogador_id']) for j in time_b]
            
            async with self.bot.db_pool.acquire() as conn:
                partida_id = await conn.fetchval('''
                    INSERT INTO partidas (torneio_id, rodada, time_a, time_b, canal_id)
                    VALUES ($1, $2, $3, $4, $5)
                    RETURNING id
                ''', torneio_id, 1, ','.join(time_a_ids), ','.join(time_b_ids), canal.id)
            
            view = VitoriaView(self, partida_id)
            
            mensagem = await canal.send(
                f"🏆 **Partida {idx} - Rodada 1**\n"
                f"**Time A:** {time_a_text}\n"
                f"**Time B:** {time_b_text}\n\n"
                f"O criador da copa deve clicar no botão do time vencedor:",
                view=view
            )
            
            async with self.bot.db_pool.acquire() as conn:
                await conn.execute('''
                    UPDATE partidas SET message_id = $1 WHERE id = $2
                ''', mensagem.id, partida_id)
        
        await channel.send(embed=embed)
        
        async with self.bot.db_pool.acquire() as conn:
            await conn.execute('''
                UPDATE torneios SET status = 'em_andamento' WHERE id = $1
            ''', torneio_id)
    
    async def criar_proxima_rodada(self, guild: discord.Guild, torneio_id: int, rodada: int, torneio_data):
        modo = torneio_data['modo']
        team_size = int(modo[0])
        
        jogadores_db = await self.get_jogadores_torneio(torneio_id)
        jogadores = [dict(j) for j in jogadores_db]
        random.shuffle(jogadores)
        
        times = []
        for i in range(0, len(jogadores), team_size):
            time = jogadores[i:i+team_size]
            times.append(time)
        
        partidas = []
        for i in range(0, len(times), 2):
            if i+1 < len(times):
                partidas.append((times[i], times[i+1]))
        
        categoria = await guild.create_category(f"Copinha – Rodada {rodada}")
        
        for idx, (time_a, time_b) in enumerate(partidas, 1):
            overwrites = {
                guild.default_role: discord.PermissionOverwrite(read_messages=False),
                guild.me: discord.PermissionOverwrite(read_messages=True)
            }
            
            for jogador in time_a + time_b:
                member = guild.get_member(jogador['jogador_id'])
                if member:
                    overwrites[member] = discord.PermissionOverwrite(read_messages=True)
            
            for role in guild.roles:
                if role.permissions.administrator:
                    overwrites[role] = discord.PermissionOverwrite(read_messages=True)
            
            canal = await categoria.create_text_channel(
                name=f"partida-{idx}",
                overwrites=overwrites
            )
            
            time_a_ids = [str(j['jogador_id']) for j in time_a]
            time_b_ids = [str(j['jogador_id']) for j in time_b]
            
            async with self.bot.db_pool.acquire() as conn:
                partida_id = await conn.fetchval('''
                    INSERT INTO partidas (torneio_id, rodada, time_a, time_b, canal_id)
                    VALUES ($1, $2, $3, $4, $5)
                    RETURNING id
                ''', torneio_id, rodada, ','.join(time_a_ids), ','.join(time_b_ids), canal.id)
            
            time_a_text = " + ".join([f"<@{j['jogador_id']}>" for j in time_a])
            time_b_text = " + ".join([f"<@{j['jogador_id']}>" for j in time_b])
            
            view = VitoriaView(self, partida_id)
            
            mensagem = await canal.send(
                f"🏆 **Partida {idx} - Rodada {rodada}**\n"
                f"**Time A:** {time_a_text}\n"
                f"**Time B:** {time_b_text}\n\n"
                f"O criador da copa deve clicar no botão do time vencedor:",
                view=view
            )
            
            async with self.bot.db_pool.acquire() as conn:
                await conn.execute('''
                    UPDATE partidas SET message_id = $1 WHERE id = $2
                ''', mensagem.id, partida_id)
    
    @app_commands.command(name="jogadores", description="Preenche o torneio com jogadores aleatórios do servidor")
    async def jogadores_aleatorios(self, interaction: discord.Interaction):
        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("❌ Apenas administradores podem usar este comando!", ephemeral=True)
            return
        
        await interaction.response.send_message("⏳ Adicionando jogadores aleatórios...", ephemeral=True)
        
        async with self.bot.db_pool.acquire() as conn:
            torneio = await conn.fetchrow('''
                SELECT t.id, t.max_jogadores, t.criador_id, t.mapa, t.modo, COUNT(tj.jogador_id) as inscritos
                FROM torneios t
                LEFT JOIN torneio_jogadores tj ON t.id = tj.torneio_id
                WHERE t.guild_id = $1 AND t.status = 'inscricoes'
                GROUP BY t.id
                ORDER BY t.created_at DESC
                LIMIT 1
            ''', interaction.guild_id)
            
            if not torneio:
                await interaction.edit_original_response(content="❌ Não há nenhum torneio aberto para inscrições!")
                return
            
            if torneio['criador_id'] != interaction.user.id:
                await interaction.edit_original_response(content="❌ Apenas o criador do torneio pode usar este comando!")
                return
        
        torneio_id = torneio['id']
        max_jogadores = torneio['max_jogadores']
        inscritos_atual = torneio['inscritos']
        vagas_restantes = max_jogadores - inscritos_atual
        
        if vagas_restantes <= 0:
            await interaction.edit_original_response(content="❌ O torneio já está lotado!")
            return
        
        membros_servidor = [m for m in interaction.guild.members if not m.bot]
        
        async with self.bot.db_pool.acquire() as conn:
            inscritos_ids = await conn.fetch('''
                SELECT jogador_id FROM torneio_jogadores WHERE torneio_id = $1
            ''', torneio_id)
            inscritos_set = {r['jogador_id'] for r in inscritos_ids}
        
        membros_disponiveis = [m for m in membros_servidor if m.id not in inscritos_set]
        
        if len(membros_disponiveis) < vagas_restantes:
            await interaction.edit_original_response(
                content=f"❌ Não há membros suficientes no servidor! Faltam {vagas_restantes} vagas mas só há {len(membros_disponiveis)} membros disponíveis."
            )
            return
        
        random.shuffle(membros_disponiveis)
        novos_jogadores = membros_disponiveis[:vagas_restantes]
        
        async with self.bot.db_pool.acquire() as conn:
            for jogador in novos_jogadores:
                await conn.execute('''
                    INSERT INTO torneio_jogadores (torneio_id, jogador_id, jogador_nome)
                    VALUES ($1, $2, $3)
                ''', torneio_id, jogador.id, str(jogador))
        
        if torneio_id in self.torneios_ativos:
            view = self.torneios_ativos[torneio_id]
            view.inscritos.extend(novos_jogadores)
            
            async with self.bot.db_pool.acquire() as conn:
                message_id = await conn.fetchval('''
                    SELECT message_id FROM torneios WHERE id = $1
                ''', torneio_id)
            
            if message_id:
                try:
                    channel = interaction.channel
                    message = await channel.fetch_message(message_id)
                    embed = message.embeds[0]
                    
                    inscritos_text = "\n".join([f"{i+1}. {m.mention}" for i, m in enumerate(view.inscritos)])
                    
                    for i, field in enumerate(embed.fields):
                        if field.name == "👥 Inscritos":
                            embed.set_field_at(i, name="👥 Inscritos", value=inscritos_text, inline=False)
                            break
                    
                    for i, field in enumerate(embed.fields):
                        if field.name == "📊 Vagas":
                            embed.set_field_at(i, name="📊 Vagas", value=f"{len(view.inscritos)}/{max_jogadores}", inline=True)
                            break
                    
                    if len(view.inscritos) == max_jogadores:
                        for item in view.children:
                            item.disabled = True
                        await message.edit(embed=embed, view=view)
                        
                        await channel.send(
                            f"🚨 Inscrições encerradas! Torneio iniciado com {len(view.inscritos)} jogadores "
                            f"no modo {torneio['modo']}, mapa {torneio['mapa']}."
                        )
                        
                        torneio_data = await self.get_torneio_data(torneio_id)
                        await self.iniciar_sorteio(channel, torneio_id, torneio_data)
                    else:
                        await message.edit(embed=embed)
                except:
                    pass
        
        await interaction.edit_original_response(
            content=f"✅ {len(novos_jogadores)} jogadores aleatórios adicionados ao torneio!"
        )
    
    @app_commands.command(name="simulador", description="Inicia um novo torneio de Stumble Guys")
    @app_commands.describe(
        mapa="Escolha o mapa do torneio",
        modo="Escolha o modo de jogo (1v1, 2v2, 3v3)",
        jogadores="Número de jogadores"
    )
    @app_commands.choices(mapa=[
        app_commands.Choice(name=m, value=m) for m in MAPAS
    ])
    @app_commands.choices(modo=[
        app_commands.Choice(name="1v1", value="1v1"),
        app_commands.Choice(name="2v2", value="2v2"),
        app_commands.Choice(name="3v3", value="3v3")
    ])
    @app_commands.choices(jogadores=[
        app_commands.Choice(name="4 jogadores", value=4),
        app_commands.Choice(name="6 jogadores", value=6),
        app_commands.Choice(name="8 jogadores", value=8),
        app_commands.Choice(name="12 jogadores", value=12),
        app_commands.Choice(name="16 jogadores", value=16)
    ])
    async def copinha(self, interaction: discord.Interaction, mapa: str, modo: str, jogadores: int):
        try:
            print(f"[COPINHA] Comando iniciado por {interaction.user} - Mapa: {mapa}, Modo: {modo}, Jogadores: {jogadores}")
            
            # Valida ANTES de responder
            if not interaction.user.guild_permissions.administrator:
                print(f"[COPINHA] Usuário {interaction.user} não é admin")
                await interaction.response.send_message("❌ Apenas administradores podem criar torneios!", ephemeral=True)
                return
            
            team_size = int(modo[0])
            if jogadores % team_size != 0:
                print(f"[COPINHA] Número de jogadores incompatível com modo")
                await interaction.response.send_message(
                    f"❌ O número de jogadores ({jogadores}) não é compatível com o modo {modo}!\n"
                    f"Para {modo}, o número de jogadores deve ser múltiplo de {team_size}.",
                    ephemeral=True
                )
                return
            
            # Responde IMEDIATAMENTE com mensagem simples
            print(f"[COPINHA] Enviando mensagem inicial...")
            await interaction.response.send_message("🏆 Criando torneio...", ephemeral=False)
            
            # Agora faz as operações do banco de dados
            print(f"[COPINHA] Inserindo torneio no banco de dados...")
            async with self.bot.db_pool.acquire() as conn:
                torneio_id = await conn.fetchval('''
                    INSERT INTO torneios (guild_id, mapa, modo, max_jogadores, criador_id)
                    VALUES ($1, $2, $3, $4, $5)
                    RETURNING id
                ''', interaction.guild_id, mapa, modo, jogadores, interaction.user.id)
            
            print(f"[COPINHA] Torneio criado com ID: {torneio_id}")
            
            print(f"[COPINHA] Criando embed...")
            embed = discord.Embed(
                title="🏆 Novo Torneio de Stumble Guys!",
                description="Clique em **Entrar** para participar!",
                color=discord.Color.gold()
            )
            
            embed.add_field(name="🗺️ Mapa", value=mapa, inline=True)
            embed.add_field(name="🎮 Modo", value=modo, inline=True)
            embed.add_field(name="📊 Vagas", value=f"0/{jogadores}", inline=True)
            embed.add_field(name="👥 Inscritos", value="Nenhum ainda", inline=False)
            
            embed.set_footer(text=f"Torneio criado por {interaction.user.name}")
            embed.timestamp = datetime.utcnow()
            
            print(f"[COPINHA] Criando view com botões...")
            view = TorneioView(self, torneio_id, jogadores)
            self.torneios_ativos[torneio_id] = view
            
            # Edita a mensagem temporária com o painel completo
            print(f"[COPINHA] Editando mensagem original...")
            await interaction.edit_original_response(content=None, embed=embed, view=view)
            
            print(f"[COPINHA] Obtendo mensagem original...")
            message = await interaction.original_response()
            
            print(f"[COPINHA] Atualizando message_id no banco...")
            async with self.bot.db_pool.acquire() as conn:
                await conn.execute('''
                    UPDATE torneios SET message_id = $1 WHERE id = $2
                ''', message.id, torneio_id)
            
            print(f"[COPINHA] ✅ Torneio {torneio_id} criado com sucesso!")
            
        except Exception as e:
            print(f"[COPINHA] ❌ ERRO: {type(e).__name__}: {e}")
            import traceback
            traceback.print_exc()
            try:
                await interaction.edit_original_response(content=f"❌ Erro ao criar torneio: {e}")
            except:
                await interaction.followup.send(f"❌ Erro ao criar torneio: {e}", ephemeral=True)


async def setup(bot):
    await bot.add_cog(Copinha(bot))
