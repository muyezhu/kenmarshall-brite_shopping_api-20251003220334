from flask import request
from flask_restful import Resource
from app.services.logger_service import logger
from app.models.product_model import ProductModel


class ProductCheckResource(Resource):
    """
    Resource for checking if a product already exists before creation.
    Useful for mobile apps to validate and warn users about duplicates.
    """
    
    def get(self):
        """
        Check if a product exists by name or barcode.
        
        Query Parameters:
        - name: Product name to check
        - barcode: Product barcode to check
        
        Returns:
        - exists: Boolean indicating if product exists
        - product: The existing product data if found
        """
        try:
            name = request.args.get("name")
            barcode = request.args.get("barcode")
            
            if not name and not barcode:
                return {
                    "message": "Either 'name' or 'barcode' parameter is required"
                }, 400
            
            # Check for existing product
            existing_product = ProductModel.find_duplicate(
                name=name,
                barcode=barcode
            )
            
            if existing_product:
                return {
                    "exists": True,
                    "product": existing_product,
                    "message": "Product already exists"
                }, 200
            else:
                return {
                    "exists": False,
                    "product": None,
                    "message": "Product does not exist"
                }, 200
                
        except Exception as e:
            logger.error(f"Error checking product existence: {e}")
            return {"message": "An error occurred while checking product"}, 500
    
    def post(self):
        """
        Check if a product exists using POST with product data in body.
        More suitable for complex product data checks.
        
        Request Body:
        {
            "name": "Product Name",
            "barcode": "1234567890"  // optional
        }
        
        Returns:
        - exists: Boolean indicating if product exists
        - product: The existing product data if found
        - suggestions: Similar products if exact match not found
        """
        try:
            data = request.get_json()
            
            if not data:
                return {"message": "Request body is required"}, 400
            
            name = data.get("name")
            barcode = data.get("barcode")
            
            if not name and not barcode:
                return {
                    "message": "Either 'name' or 'barcode' is required in request body"
                }, 400
            
            # Check for exact duplicate
            existing_product = ProductModel.find_duplicate(
                name=name,
                barcode=barcode
            )
            
            if existing_product:
                return {
                    "exists": True,
                    "product": existing_product,
                    "suggestions": [],
                    "message": "Exact product match found"
                }, 200
            
            # If no exact match, find similar products by name
            suggestions = []
            if name:
                similar_products = ProductModel.find_by_name(name, top_k=5)
                suggestions = similar_products
            
            return {
                "exists": False,
                "product": None,
                "suggestions": suggestions,
                "message": f"No exact match found, {len(suggestions)} similar products suggested" if suggestions else "No matching products found"
            }, 200
            
        except Exception as e:
            logger.error(f"Error checking product existence via POST: {e}")
            return {"message": "An error occurred while checking product"}, 500