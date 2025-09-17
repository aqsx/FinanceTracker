from flask import current_app
from pymongo import MongoClient
from bson import ObjectId
from pymongo.errors import PyMongoError

mongo_client = None


def init_db(app):
	global mongo_client
	if mongo_client is None:
		mongo_client = MongoClient(app.config['MONGO_URI'])
		app.mongo_client = mongo_client
		app.db = mongo_client.get_default_database()
		# Ensure indexes
		try:
			app.db['categories'].create_index('name', unique=True)
			app.db['budgets'].create_index([('category', 1), ('month', 1)], unique=True)
			app.db['transactions'].create_index([('date', -1)])
			app.db['transactions'].create_index('category')
		except PyMongoError:
			pass


def get_db():
	return current_app.db


def get_collection(collection_name):
	return get_db()[collection_name]


def to_object_id(id_str):
	try:
		return ObjectId(id_str)
	except Exception:
		return None
