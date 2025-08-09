from telethon import TelegramClient, events
from telethon.tl import types, functions
import logging
import asyncio
import time
from telethon.tl.types import Channel
LOG_FILE = "log.txt"
logging.basicConfig(
    level=logging.INFO,  # Set logging level to INFO (use DEBUG for more details)
    format="%(asctime)s - %(levelname)s - %(message)s",  # Log format
    handlers=[
        logging.FileHandler(LOG_FILE),  # Log to file
        logging.StreamHandler()         # Optional: Log to console
    ]
)

logger = logging.getLogger(__name__)

api_id = #api_id_here
api_hash = #api_hash_here

client = TelegramClient('client_name', api_id, api_hash)

target_channels = [
]

exclude_channels = [
    None
    #Channels to exclude from aggregation go here
]

aggregator_channel = # Channel to send messages to

@client.on(events.NewMessage(chats=target_channels))
async def newMessageListener(event):
    message = event.message
    await my_send_message(message)

async def my_send_message(message):
    try:
        agg_channel_entity = await client.get_entity(aggregator_channel)
        await client.forward_messages(agg_channel_entity, message)
        chanEntity = await client.get_entity(message.peer_id.channel_id)
        await client.send_read_acknowledge(chanEntity, message)
    except Exception as e:
        logger.error("An error occured", exc_info=True)
        return
        
async def my_catch_up():
        for chan in target_channels:
            fullChan = await client(functions.channels.GetFullChannelRequest(channel=chan))
            unreadCount = fullChan.full_chat.unread_count
    
            chanEntity = await client.get_entity(chan)
            async for message in client.iter_messages(chanEntity, limit=unreadCount):
                await my_send_message(message)

async def my_get_target_chans():
    diags = await client.get_dialogs()
    for diag in diags:
        if isinstance(diag.entity, Channel) and diag.entity.username not in exclude_channels:
            target_channels.append(diag.entity.username)
        
async def main():
    await client.start('') #phone number or whatever
    await my_get_target_chans()
    await my_catch_up()
    await client.run_until_disconnected()
    
if __name__ == "__main__":
    while True:
        try:
            logger.info("Starting script")
            asyncio.run(main())
        except Exception as e:
            logger.error("An error occured", exc_info=True)
            raise