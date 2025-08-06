import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True
intents.guilds = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

TOKEN = "MTQwMjcxNjQ3ODc3NTYyMzg2MQ.GEQH3C.UlTIxv-nQqQOhWAyjOdGyxwljmt-jfvAuKso8A"
GUILD_ID = 1365329390757482587
TICKET_CHANNEL_ID = 1365342046079942806
SUPPORT_ROLE_ID = 1365342588516827316

class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(CreateTicketButton())

class CreateTicketButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="🎟️ Create Ticket", style=discord.ButtonStyle.primary, custom_id="create_ticket")

    async def callback(self, interaction: discord.Interaction):
        user = interaction.user
        channel = interaction.channel

        thread_name = f"ticket-{user.name}"
        existing = discord.utils.get(channel.threads, name=thread_name)

        if existing:
            await interaction.response.send_message(f"❌ আপনার একটি টিকিট ইতিমধ্যেই আছে: <#{existing.id}>", ephemeral=True)
            return

        thread = await channel.create_thread(
            name=thread_name,
            type=discord.ChannelType.private_thread,
            invitable=False
        )

        await thread.add_user(user)
        support_role = interaction.guild.get_role(SUPPORT_ROLE_ID)
        for member in support_role.members:
            await thread.add_user(member)

        await thread.send(
            f"🎟️ হ্যালো {user.mention}, স্বাগতম! আমাদের টিম শীঘ্রই আপনার সাথে যোগাযোগ করবে।\n"
            f"যদি আপনি টিকিট বন্ধ করতে চান, নিচের বাটনে ক্লিক করুন।",
            view=CloseView()
        )

        await interaction.response.send_message(f"✅ টিকিট তৈরি হয়েছে: <#{thread.id}>", ephemeral=True)

class CloseView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(CloseTicketButton())

class CloseTicketButton(discord.ui.Button):
    def __init__(self):
        super().__init__(label="🔒 Close Ticket", style=discord.ButtonStyle.danger, custom_id="close_ticket")

    async def callback(self, interaction: discord.Interaction):
        thread = interaction.channel
        member = interaction.user

        support_role = interaction.guild.get_role(SUPPORT_ROLE_ID)
        if support_role not in member.roles:
            await interaction.response.send_message("❌ শুধুমাত্র Support টিম সদস্যরা টিকিট বন্ধ করতে পারবেন।", ephemeral=True)
            return

        await interaction.response.send_message("✅ টিকিট সফলভাবে বন্ধ করা হয়েছে।", ephemeral=True)
        await thread.edit(archived=True, locked=True)

@bot.event
async def on_ready():
    print(f"✅ Logged in as {bot.user}!")
    bot.add_view(TicketView())

    channel = bot.get_channel(TICKET_CHANNEL_ID)
    if channel:
        await channel.send("টিকিট তৈরি করতে নিচের বাটনে ক্লিক করুন।", view=TicketView())

bot.run(TOKEN)
