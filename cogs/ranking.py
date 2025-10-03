import discord
from discord import app_commands
from discord.ext import commands


class Ranking(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="ranking", description="Mostra o ranking geral da Copinha")
    async def ranking(self, interaction: discord.Interaction):
        await interaction.response.defer()
        
        ranking_data = await self.bot.get_ranking(10)
        
        if not ranking_data:
            await interaction.followup.send(
                "📊 Nenhum dado de ranking disponível ainda!",
                ephemeral=True
            )
            return
        
        embed = discord.Embed(
            title="🏅 Ranking da Copinha",
            description="Top 10 jogadores com mais pontos",
            color=discord.Color.gold()
        )
        
        medals = ["🥇", "🥈", "🥉"]
        
        ranking_text = ""
        for idx, record in enumerate(ranking_data, 1):
            medal = medals[idx-1] if idx <= 3 else f"{idx}º"
            ranking_text += f"{medal} - <@{record['jogador_id']}> → **{record['pontos']} pts**\n"
        
        embed.description = ranking_text
        
        await interaction.followup.send(embed=embed)
    
    @app_commands.command(name="meuspontos", description="Mostra seus pontos no ranking")
    async def meuspontos(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)
        
        pontos = await self.bot.get_player_points(interaction.user.id)
        
        embed = discord.Embed(
            title="🎯 Seus Pontos",
            description=f"Você tem atualmente **{pontos} pontos**.",
            color=discord.Color.blue()
        )
        
        embed.set_footer(text=f"Continue participando dos torneios para ganhar mais pontos!")
        
        await interaction.followup.send(embed=embed, ephemeral=True)


async def setup(bot):
    await bot.add_cog(Ranking(bot))
