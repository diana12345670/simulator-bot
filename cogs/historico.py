import discord
from discord import app_commands
from discord.ext import commands
from datetime import datetime


class Historico(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @app_commands.command(name="campeoes", description="Mostra o histórico de campeões da Copinha")
    async def campeoes(self, interaction: discord.Interaction):
        await interaction.response.defer()
        
        campeoes_data = await self.bot.get_campeoes(10)
        
        if not campeoes_data:
            await interaction.followup.send(
                "📜 Nenhum campeão registrado ainda!",
                ephemeral=True
            )
            return
        
        embed = discord.Embed(
            title="📜 Histórico de Campeões",
            description="Últimos vencedores da Copinha",
            color=discord.Color.purple()
        )
        
        historico_text = ""
        for record in campeoes_data:
            data_formatada = record['data'].strftime("%d/%m/%Y")
            historico_text += (
                f"🏆 <@{record['jogador_id']}> "
                f"(Mapa **{record['mapa']}**, {record['modo']}, {data_formatada})\n"
            )
        
        embed.description = historico_text
        
        await interaction.followup.send(embed=embed)


async def setup(bot):
    await bot.add_cog(Historico(bot))
