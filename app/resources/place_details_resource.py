from flask import request
from flask_restful import Resource
from app.services.logger_service import logger
from app.services.google_maps_service import google_maps_service
from app.models.store_model import StoreModel


class PlaceDetailsResource(Resource):
    """
    Resource for getting detailed information about a place from Google Places API.
    Used after user selects a place from autocomplete suggestions.
    """
    
    def get(self):
        """
        Get detailed place information using place_id.
        
        Query Parameters:
        - place_id: The Google Places place_id (required)
        - fields: Comma-separated list of fields to return (optional)
        
        Returns:
        - place_details: Detailed information about the place
        - existing_store: If this place already exists in our database
        """
        try:
            place_id = request.args.get("place_id")
            fields_param = request.args.get("fields")
            
            if not place_id:
                return {"message": "place_id parameter is required"}, 400
            
            # Parse fields if provided
            fields = None
            if fields_param:
                fields = fields_param.split(",")
            
            # Get place details from Google
            place_details = google_maps_service.get_place_details(
                place_id=place_id,
                fields=fields
            )
            
            # Check if this store already exists in our database
            existing_store = StoreModel.get_by_place_id(place_id)
            
            response = {
                "place_details": place_details,
                "existing_store": existing_store,
                "is_new_store": existing_store is None
            }
            
            return response, 200
            
        except ValueError as ve:
            logger.warning(f"Place details lookup failed for place_id={place_id}: {ve}")
            return {"message": str(ve)}, 404
        except ConnectionError as ce:
            logger.error(f"Google Maps connection error: {ce}")
            return {"message": "Google Maps service unavailable"}, 503
        except Exception as e:
            logger.error(f"Error getting place details: {e}")
            return {"message": "An error occurred while fetching place details"}, 500