from app.db import db  # Import the database connection
from bson import ObjectId  # Import ObjectId for MongoDB document IDs
from pymongo import ReturnDocument  # Import ReturnDocument for returning updated documents

class StoreModel:
    """
    A model class for interacting with the 'stores' collection in the database.
    Provides methods to ensure a store exists or create it if it doesn't.
    """

    @staticmethod
    def get_or_create(store_data: dict):
        """
        Ensures a store exists in the database. If the store does not exist, it inserts it.
        Returns the _id of the matched or newly inserted store.

        :param store_data: A dictionary containing store details (e.g., name, location).
        :return: The _id of the matched or inserted store.
        :raises ValueError: If the store name is not provided in the input data.
        """
        # Extract the store name and place_id from the input data
        store_name = store_data.get("store")
        place_id = store_data.get("place_id")

        # Raise an error if place_id is missing
        if not place_id:
            raise ValueError("Store place_id is required")

        # Use place_id as the unique identifier for the store
        query = {"place_id": place_id}
        
        # Prepare the data to be inserted if the store is new
        # This prevents inserting fields with None values
        update_data = {"$setOnInsert": {k: v for k, v in store_data.items() if v is not None}}

        # Find a store by place_id and update it, or insert it if it doesn't exist (upsert=True)
        # Using $setOnInsert ensures that we only write the data when a new document is created
        store = db.stores.find_one_and_update(
            query,
            update_data,
            upsert=True,
            return_document=ReturnDocument.AFTER
        )
        # Return the unique _id of the store (either existing or newly created)
        return store["_id"]

    @staticmethod
    def get(store_id):
        store = db.stores.find_one({"_id": ObjectId(store_id)})
        if store:
            store["_id"] = str(store["_id"])
        return store

    @staticmethod
    def get_all():
        stores = list(db.stores.find())
        for store in stores:
            store["_id"] = str(store["_id"])
        return stores
