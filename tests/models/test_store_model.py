import sys
import unittest
from unittest.mock import MagicMock, patch
from bson import ObjectId
from pymongo import ReturnDocument

# Mock heavy dependencies before they are imported by app code
MOCK_MODULES = [
    "faiss",
    "sentence_transformers",
    "app.services.ai_service",
    "app.services.google_maps_service",
]
for mod_name in MOCK_MODULES:
    sys.modules.setdefault(mod_name, MagicMock())

from app.models.store_model import StoreModel


class TestStoreModelGetOrCreate(unittest.TestCase):
    def setUp(self):
        self.patcher = patch("app.models.store_model.db")
        self.mock_db = self.patcher.start()
        self.mock_collection = MagicMock()
        self.mock_db.stores = self.mock_collection

    def tearDown(self):
        self.patcher.stop()

    def test_get_or_create_new_store(self):
        expected_id = ObjectId()
        self.mock_collection.find_one_and_update.return_value = {"_id": expected_id}

        store_data = {"name": "Test Store", "place_id": "place123"}
        result = StoreModel.get_or_create(store_data)

        self.assertEqual(result, expected_id)
        self.mock_collection.find_one_and_update.assert_called_once_with(
            {"place_id": "place123"},
            {"$set": {"name": "Test Store", "place_id": "place123", "store": "Test Store"}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )

    def test_get_or_create_updates_existing_store(self):
        expected_id = ObjectId()
        self.mock_collection.find_one_and_update.return_value = {"_id": expected_id}

        store_data = {
            "name": "Existing Store",
            "place_id": "place456",
            "address": "123 Updated St",
            "phone": "555-5555",
        }

        result = StoreModel.get_or_create(store_data)

        self.assertEqual(result, expected_id)
        self.mock_collection.find_one_and_update.assert_called_once_with(
            {"place_id": "place456"},
            {
                "$set": {
                    "name": "Existing Store",
                    "place_id": "place456",
                    "store": "Existing Store",
                    "address": "123 Updated St",
                    "phone": "555-5555",
                }
            },
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )

    def test_get_or_create_missing_place_id(self):
        with self.assertRaisesRegex(ValueError, "Store place_id is required"):
            StoreModel.get_or_create({"name": "Store Without Place"})

    def test_get_or_create_missing_name(self):
        with self.assertRaisesRegex(ValueError, "Store name is required"):
            StoreModel.get_or_create({"place_id": "place789"})


if __name__ == "__main__":
    unittest.main()
