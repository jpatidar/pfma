import os
from motor.motor_asyncio import AsyncIOMotorClient
from typing import Optional

class MongoDB:
    client: Optional[AsyncIOMotorClient] = None

mongodb = MongoDB()

async def connect_to_mongo():
    mongo_uri = os.getenv("MONGO_URI", "mongodb://mongodb:27017")
    mongodb.client = AsyncIOMotorClient(mongo_uri)
    database = mongodb.client.get_database("finance_app")
    return database

async def close_mongo_connection():
    if mongodb.client:
        mongodb.client.close()

async def get_database():
    if mongodb.client is None:
        await connect_to_mongo()
    return mongodb.client.get_database("finance_app")
