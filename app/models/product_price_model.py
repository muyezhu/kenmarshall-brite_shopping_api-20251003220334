from bson import ObjectId
from datetime import datetime, timezone
from app.db import db


class ProductPriceModel:
    @staticmethod
    def add_or_update_price(product_id, store_id, price, currency="JMD"):
        """
        Adds or updates a price entry linking a product and a store.
        Prevents duplicate price entries for the same product-store combination.
        
        :param product_id: The product's ObjectId or string
        :param store_id: The store's ObjectId or string
        :param price: The price value
        :param currency: The currency code (default: JMD)
        :return: Tuple of (price_doc_id, is_new) where is_new indicates if a new entry was created
        """
        product_oid = ObjectId(product_id) if isinstance(product_id, str) else product_id
        store_oid = ObjectId(store_id) if isinstance(store_id, str) else store_id
        
        price_doc = {
            "product_id": product_oid,
            "store_id": store_oid,
            "price": price,
            "currency": currency,
            "last_updated": datetime.now(timezone.utc)
        }
        
        # Use upsert to update existing or insert new
        result = db.product_prices.find_one_and_update(
            {
                "product_id": product_oid,
                "store_id": store_oid
            },
            {"$set": price_doc},
            upsert=True,
            return_document=True  # Return the document after update
        )
        
        # Check if this was a new insertion or update
        is_new = result is None or "_id" not in result
        
        if result:
            return result["_id"], is_new
        else:
            # Fallback for new insertion
            inserted = db.product_prices.insert_one(price_doc)
            return inserted.inserted_id, True
    
    @staticmethod
    def add_price(product_id, store_id, price, currency="JMD"):
        """
        Legacy method - adds a price entry linking a product and a store.
        Redirects to add_or_update_price for backward compatibility.
        """
        price_id, _ = ProductPriceModel.add_or_update_price(product_id, store_id, price, currency)
        return price_id

    @staticmethod
    def get_prices_for_product(product_id):
        """
        Returns a list of prices for a given product, enriched with store details.
        """
        pipeline = [
            {"$match": {"product_id": ObjectId(product_id)}},
            {
                "$lookup": {
                    "from": "stores",
                    "localField": "store_id",
                    "foreignField": "_id",
                    "as": "store"
                }
            },
            {"$unwind": "$store"},
            {"$sort": {"price": 1}}
        ]
        prices = list(db.product_prices.aggregate(pipeline))

        # Convert ObjectId fields to string for client response
        for price in prices:
            price["_id"] = str(price["_id"])
            price["product_id"] = str(price["product_id"])
            price["store_id"] = str(price["store_id"])
            price["store"]["_id"] = str(price["store"]["_id"])

        return prices

    @staticmethod
    def get_lowest_price(product_id):
        """
        Returns the store and price info for the lowest available price.
        """
        pipeline = [
            {"$match": {"product_id": ObjectId(product_id)}},
            {
                "$lookup": {
                    "from": "stores",
                    "localField": "store_id",
                    "foreignField": "_id",
                    "as": "store"
                }
            },
            {"$unwind": "$store"},
            {"$sort": {"price": 1}},
            {"$limit": 1}
        ]
        result = list(db.product_prices.aggregate(pipeline))
        if not result:
            return None

        item = result[0]
        item["_id"] = str(item["_id"])
        item["product_id"] = str(item["product_id"])
        item["store_id"] = str(item["store_id"])
        item["store"]["_id"] = str(item["store"]["_id"])
        return item
