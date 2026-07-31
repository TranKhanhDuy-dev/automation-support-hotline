from dotenv import load_dotenv
from pymongo import MongoClient
import os

load_dotenv() 
client = MongoClient(os.getenv("MONGODB_URL"))

db = client["support_system"]

ticket_collection = db["tickets"]