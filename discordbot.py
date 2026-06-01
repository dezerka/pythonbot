import json

import discord
from discord import app_commands, ui
from discord.ext import commands
import os
from dotenv import load_dotenv
import logging
from pathlib import Path
# Налаштування логування
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Завантаження .env файлу
load_dotenv()


# ─── Модальна форма ───────────────────────────────────────────────────────────
class SurveyModal(ui.Modal, title="📋 Анкета учасника"):

    age_name = ui.TextInput(
        label="Ваш вік, нікнейм у Minecraft?",
        style=discord.TextStyle.short,
        placeholder="Наприклад: 21, dezerka",
        required=True,
        max_length=50,
    )

    micro = ui.TextInput(
        label="Чи маєш мікрофон для голосового чату?",
        style=discord.TextStyle.short,
        placeholder="Так/Ні",
        required=True,
        max_length=50,
    )

    expirience = ui.TextInput(
        label="Чи мав досвід гри з Create та його аддонами?",
        style=discord.TextStyle.paragraph,
        placeholder="Відповідь",
        required=True,
        max_length=300,
    )

    about = ui.TextInput(
        label="Розкажіть про себе",
        style=discord.TextStyle.paragraph,
        placeholder="Ваші інтереси, хобі, чому приєднуєтесь до серверу...",
        required=True,
        min_length=20,
        max_length=300,
    )

    expectations = ui.TextInput(
        label="Ви шукаєте пвп чи мирної гри?",
        style=discord.TextStyle.paragraph,
        placeholder="Ваші очікування",
        required=True,
        max_length=300,
    )

    async def on_submit(self, interaction: discord.Interaction):
        expirience_val   = self.expirience.value or "не вказано"
        expect_val = self.expectations.value or "не вказано"

        # Підтвердження автору (тільки він бачить)
        await interaction.response.send_message(
            "✅ Дякуємо! Твою анкету отримано і передано адмінам.",
            ephemeral=True,
        )

        # Знайти канал "анкети"
        survey_channel = discord.utils.get(interaction.guild.text_channels, name="📗вступ")
        if not survey_channel:
            logger.error("❌ Канал '📗вступ' не знайдено на сервері!")
            return

        # Знайти роль "Адмінка"
        admin_role   = discord.utils.get(interaction.guild.roles, name="Адмінка")
        role_mention = admin_role.mention if admin_role else "@Адмінка"

        # Embed з відповідями
        embed = discord.Embed(
            title="📋 Нова анкета",
            color=discord.Color.blurple(),
            timestamp=interaction.created_at,
        )
        embed.set_author(
            name=str(interaction.user),
            icon_url=interaction.user.display_avatar.url,
        )
        embed.add_field(name="👤 Ім'я",      value=self.age_name.value,  inline=True)
        embed.add_field(name="Мікрофон",        value=self.micro.value,   inline=True)
        embed.add_field(name="Досвід з кріейт",      value=expirience_val,         inline=False)
        embed.add_field(name="📝 Про себе",   value=self.about.value, inline=False)
        embed.add_field(name="Відношення до пвп/очікування", value=expect_val,       inline=False)
        embed.set_footer(text=f"ID: {interaction.user.id}")

        await survey_channel.send(
            content=f"{role_mention} — нова анкета від {interaction.user.mention}!",
            embed=embed,
            allowed_mentions=discord.AllowedMentions(roles=True),
        )

        logger.info(f"📨 Анкета від {interaction.user} надіслана в #{survey_channel.name}")

    async def on_error(self, interaction: discord.Interaction, error: Exception):
        await interaction.response.send_message(
            "❌ Сталася помилка під час обробки анкети.", ephemeral=True
        )
        raise error


# ─── Кнопка під гайдом ────────────────────────────────────────────────────────
class ApplyView(ui.View):
    def __init__(self):
        # timeout=None — кнопка живе вічно (навіть після перезапуску бота)
        super().__init__(timeout=None)

    @ui.button(
        label="📝 Подати анкету",
        style=discord.ButtonStyle.primary,
        custom_id="open_survey_modal",   # стабільний ID для persistent view
    )
    async def open_modal(self, interaction: discord.Interaction, button: ui.Button):
        await interaction.response.send_modal(SurveyModal())


# ─── Клієнт ───────────────────────────────────────────────────────────────────
class Bot(discord.Client):
    def __init__(self):
        super().__init__(intents=discord.Intents.default())
        self.tree = app_commands.CommandTree(self)

    async def setup_hook(self):
        # Реєструємо persistent view ДО того, як бот підключиться
        self.add_view(ApplyView())
        await self.tree.sync()
        print("Slash-команди синхронізовано.")

    async def on_ready(self):
        print(f"Бот запущено як {self.user} (ID: {self.user.id})")

bot = Bot()


# ─── /setup-заявка — публікує гайд із кнопкою в канал "заявка" ───────────────
@bot.tree.command(
    name="setup-заявка",
    description="[Адмін] Опублікувати гайд із кнопкою в канал #заявка",
)
@app_commands.default_permissions(administrator=True)
async def setup_apply(interaction: discord.Interaction):
    apply_channel = discord.utils.get(interaction.guild.text_channels, name="заявка")
    if not apply_channel:
        await interaction.response.send_message(
            "❌ Канал 'заявка' не знайдено. Створи його і спробуй знову.",
            ephemeral=True,
        )
        return

    # Embed-гайд
    guide_embed = discord.Embed(
        title="Анкета!",
        description=(
            "Заповніть цю маленьку анкету, щоб дати адміністрації познайомитися з вами.\n"
            "Просимо відповідати на питання анкети та співбесіди відкрито, ми не маємо на меті вам відмовити."
        ),
        color=discord.Color.green(),
    )
    guide_embed.set_footer(text="Анкету подавайте лише один раз.")

    # Надіслати гайд із кнопкою
    await apply_channel.send(embed=guide_embed, view=ApplyView())

    await interaction.response.send_message(
        f"✅ Гайд опубліковано в {apply_channel.mention}!", ephemeral=True
    )

# ─── Команди для керування очками ───────────────────────────────────────────────────────────────────

DB_FILE = Path("points.json")
CONFIG_FILE = Path("leaderboard_config.json")

DEFAULT_POINTS = {
    "Kaizer Raich": 0,
    "Mirai Federation": 0,
    "Maelstrom": 0,
}
# --- БД очків ---

def load_db():
    if not DB_FILE.exists():
        save_db(DEFAULT_POINTS)
    with DB_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

def save_db(data):
    with DB_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# --- Конфіг (де живе повідомлення лідерборду) ---

def load_config():
    if not CONFIG_FILE.exists():
        return {}
    with CONFIG_FILE.open("r", encoding="utf-8") as f:
        return json.load(f)

def save_config(data):
    with CONFIG_FILE.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

# --- Embed лідерборду ---

def build_leaderboard_embed():
    db = load_db()
    sorted_db = sorted(db.items(), key=lambda x: x[1], reverse=True)
    medals = ["🥇", "🥈", "🥉"]
    embed = discord.Embed(title="🏆 Таблиця домінації", color=discord.Color.blue())
    for i, (name, points) in enumerate(sorted_db):
        medal = medals[i] if i < len(medals) else "▪️"
        embed.add_field(name=f"{medal} {name}", value=f"`{points}` очок", inline=False)
    return embed

# --- Оновлення закріпленого повідомлення ---

async def update_leaderboard_message(bot: commands.Bot):
    config = load_config()
    channel_id = config.get("channel_id")
    message_id = config.get("message_id")
    if not channel_id or not message_id:
        return  # Ще не налаштовано

    channel = bot.get_channel(channel_id)
    if channel is None:
        return

    try:
        message = await channel.fetch_message(message_id)
        await message.edit(embed=build_leaderboard_embed())
    except discord.NotFound:
        # Повідомлення видалили — скидаємо конфіг
        save_config({})

# -----------------------------------------------
# КОМАНДИ
# -----------------------------------------------

@bot.tree.command(name="setup_leaderboard", description="Закріпити лідерборд у цьому каналі (Тільки Адмін)")
async def setup_leaderboard(interaction: discord.Interaction):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Немає прав адміністратора.", ephemeral=True)
        return

    await interaction.response.defer(ephemeral=True)

    embed = build_leaderboard_embed()
    message = await interaction.channel.send(embed=embed)

    save_config({
        "channel_id": interaction.channel.id,
        "message_id": message.id
    })

    await interaction.followup.send(
        f"✅ Лідерборд закріплено в <#{interaction.channel.id}>! Він буде оновлюватися автоматично.",
        ephemeral=True
    )


@bot.tree.command(name="leaderboard", description="Показати очки фракцій")
async def leaderboard(interaction: discord.Interaction):
    await interaction.response.send_message(embed=build_leaderboard_embed())


@bot.tree.command(name="points", description="Додати очки фракції (Тільки Адмін)")
@app_commands.choices(faction=[
    app_commands.Choice(name="Kaizer Raich", value="Kaizer Raich"),
    app_commands.Choice(name="Mirai Federation", value="Mirai Federation"),
    app_commands.Choice(name="Maelstrom", value="Maelstrom")
])
async def add(interaction: discord.Interaction, faction: app_commands.Choice[str], points: int):
    if not interaction.user.guild_permissions.administrator:
        await interaction.response.send_message("❌ Немає прав адміністратора.", ephemeral=True)
        return

    db = load_db()
    db[faction.value] = db.get(faction.value, 0) + points
    save_db(db)

    # Оновлюємо закріплене повідомлення
    await update_leaderboard_message(interaction.client)

    await interaction.response.send_message(
        f"✅ Фракції **{faction.value}** додано `{points}` очок!",
        ephemeral=True
    )
# ─── Запуск ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token:
        raise ValueError("❌ DISCORD_TOKEN не знайден у .env файлі!")
    bot.run(token)