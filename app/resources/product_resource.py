from flask_restful import Resource
from flask import request
from app.services.logger_service import logger
from app.models.product_model import ProductModel
from app.models.store_model import StoreModel
from app.models.product_price_model import ProductPriceModel


class ProductResource(Resource):
    def get(self, product_id=None):
        try:
            # Find by the product id
            if product_id:
                return ProductModel.get_one(product_id), 200
            # Find by name
            name = request.args.get("name")

            if name:
                products = ProductModel.find_by_name(name)
                return products, 200

            # All products - to include pagination or some explore/filtering options
            return ProductModel.get_all(), 200
        except Exception as e:
            logger.error(f"Error occurred while fetching product(s): {e}")
            return {"message": "An error occurred"}, 500

    # Expects JSON: {"product_data": {...}, "store_info": {"place_id": ..., ...}, "price": ..., "currency": ...}
    def post(self):
        try:
            data = request.get_json()

            product_data = data.get("product_data")
            store_info = data.get("store_info")
            price = data.get("price")
            currency = data.get("currency", "JMD")  # Default currency if not provided
            check_duplicate = data.get("check_duplicate", True)  # Option to skip duplicate check

            # Basic validation
            if not product_data or not product_data.get("name"):
                return {"message": "Product data with name is required"}, 400
            if not store_info:
                return {"message": "Store info is required"}, 400
            if not store_info.get("place_id"):
                return {"message": "Store place_id is required"}, 400
            if price is None or not isinstance(price, (int, float)):
                return {"message": "Price is required and must be a number"}, 400

            # Get or create store (handles duplicates via place_id)
            store_id = StoreModel.get_or_create(store_info)

            # Check for existing product or create new one
            if check_duplicate:
                product_id, is_new_product = ProductModel.get_or_create(product_data)
            else:
                # Force create new product without checking
                product_id = ProductModel.add_product(product_data)
                is_new_product = True

            # Add or update product price (handles duplicates)
            price_id, is_new_price = ProductPriceModel.add_or_update_price(
                product_id, store_id, price, currency
            )

            response_data = {
                "product_id": str(product_id),
                "store_id": str(store_id),
                "price_id": str(price_id),
                "is_new_product": is_new_product,
                "is_new_price": is_new_price
            }
            
            if is_new_product:
                response_data["message"] = "Product created successfully"
                return response_data, 201
            else:
                response_data["message"] = "Product already exists, price updated" if not is_new_price else "Product already exists, new price added"
                return response_data, 200
        except ValueError as ve:
            logger.error(f"Validation error while adding a new product: {ve}")
            return {"message": str(ve)}, 400
        except Exception as e:
            logger.error(f"Error occurred while adding a new product: {e}")
            return {"message": "An error occurred"}, 500

    def put(self, product_id):
        data = request.get_json()
        # self.product_model.update_one({"_id": product_id}, data)
        return {"status": "success"}, 200

    def delete(self, product_id):
        # mongo.db.products.delete_one({"_id": product_id})
        return {"status": "success"}, 200
