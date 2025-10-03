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
        Uses place_id as the primary identifier to prevent duplicates.
        Returns the _id of the matched or newly inserted store.

        :param store_data: A dictionary containing store details (e.g., name, place_id, location).
        :return: The _id of the matched or inserted store.
        :raises ValueError: If the place_id is not provided in the input data.
        """
        # Extract the store name and place_id from the input data
        store_name = store_data.get("store") or store_data.get("name")
        place_id = store_data.get("place_id")

        # Raise an error if place_id is missing - it's our primary identifier
        if not place_id:
            raise ValueError("Store place_id is required")

        # Remove None values from the store_data to avoid inserting empty fields
        clean_data = {k: v for k, v in store_data.items() if v is not None}
        
        # Ensure consistent naming
        if "name" in clean_data and "store" not in clean_data:
            clean_data["store"] = clean_data["name"]
        elif "store" in clean_data and "name" not in clean_data:
            clean_data["name"] = clean_data["store"]

        # Use place_id as the unique identifier for stores
        # This prevents duplicate stores from Google Places
        store = db.stores.find_one_and_update(
            {"place_id": place_id},                 # Match by place_id (unique Google identifier)
            {"$setOnInsert": clean_data},           # Only insert if new
            upsert=True,
            return_document=ReturnDocument.AFTER
        )

        return store["_id"]

    @staticmethod
    def get(store_id):
        store = db.stores.find_one({"_id": ObjectId(store_id)})
        if store:
            store["_id"] = str(store["_id"])
        return store

    @staticmethod
    def get_by_place_id(place_id: str):
        """
        Retrieves a store by its Google place_id.
        
        :param place_id: The Google Places place_id
        :return: The store document if found, None otherwise
        """
        store = db.stores.find_one({"place_id": place_id})
        if store:
            store["_id"] = str(store["_id"])
        return store
    
    @staticmethod
    def get_all():
        stores = list(db.stores.find())
        for store in stores:
            store["_id"] = str(store["_id"])
        return stores
