import discord, os
from discord.ext import tasks
import asyncio
from resulter import fetch_results
from dotenv import load_dotenv
from keep_alive import keep_alive

load_dotenv()

keep_alive()

intents = discord.Intents.default()
intents.message_content = True


# Global state
CHANNELS = []
STATE = {
    "last_modified": None,
    "items_count": 0
}

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'Logged in as {client.user}')
    if not the_loop.is_running():
        the_loop.start()

@client.event
async def on_message(message):
    if message.author == client.user:
        return

    # "goon initiate" command
    if message.author.guild_permissions.administrator:
        if message.content.startswith("goon initiate"):
            if message.channel.id not in CHANNELS:
                CHANNELS.append(message.channel.id)
                
                # Matching your original embed style
                em = discord.Embed(
                    title="Starting CBSE goon session in this channel.", 
                    url="https://results.cbse.nic.in/",
                    description="Goonbot ready", 
                    color=discord.Color.blue()
                )
                await message.channel.send(embed=em)
            else:
                await message.channel.send("Monitor already active in this channel.")
        if message.content.startswith("goon stop"):
            CHANNELS.remove(message.channel.id)
            em = discord.Embed(
                title="Goonergy reactor stopped.", 
                url="https://results.cbse.nic.in/",
                description="Goonbot stopped in the channel", 
                color=discord.Color.blue()
            )
            await message.channel.send(embed=em)

    else:
        await message.channel.send("Admin perms required.")
        

@tasks.loop(seconds=60)
async def the_loop():
    # Only run if there is actually a channel to report to
    if not CHANNELS:
        return

    loop = asyncio.get_event_loop() 
    
    # Pass current memory to your logic function
    result = await loop.run_in_executor(
        None, fetch_results, STATE["last_modified"], STATE["items_count"]
    ) 

    if "e" in result:
        print(f"Fetch Error: {result['e']}")
        return

    # Update state for next check
    STATE["last_modified"] = result.get("last_mod")
    
    # Check if a new link was found
    if result.get("changed"):
        # Create the alert embed
        alert_em = discord.Embed(
            title="NEW CBSE RESULT LINK DETECTED",
            url="https://results.cbse.nic.in/",
            description=f"Total results now available: **{result.get('items')}**",
            color=discord.Color.green() # Green for success/new results
        )
        alert_em.set_footer(text="Goonbot Monitor • April 2026")

        # Send to all registered channels
        for channel_id in CHANNELS:
            channel = client.get_channel(channel_id)
            if channel:
                await channel.send(embed=alert_em)
    else:
        for channel_id in CHANNELS:
            channel = client.get_channel(channel_id)
            if channel:
                await channel.send(embed=discord.Embed(title="No changes", description="No changes to the results website", color=discord.Color.red()))    

    # Always update count to keep logic consistent
    STATE["items_count"] = result.get("items", 0)

@the_loop.before_loop
async def before_the_loop():
    await client.wait_until_ready()

client.run(os.environ["TOKEN"])
