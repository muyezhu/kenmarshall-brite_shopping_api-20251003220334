from flask import request
from flask_restful import Resource
from app.services.google_maps_service import google_maps_service
from app.services.logger_service import logger


class StoreAutocompleteResource(Resource):
    """
    Resource for providing real-time store suggestions using Google Places Autocomplete API.
    Designed for mobile app integration where users type store names and get instant suggestions.
    """
    
    def get(self):
        """
        Returns autocomplete suggestions for stores based on user input.
        
        Query Parameters:
        - input: The partial text string to search for (required)
        - location: Optional latitude,longitude to bias results (e.g., "18.0179,-76.8099")
        - radius: Optional search radius in meters (default: 50000)
        - session_token: Optional session token for billing optimization
        
        Returns:
        - List of store suggestions with place_id, name, and description
        """
        input_text = request.args.get("input")
        location = request.args.get("location")  # Format: "lat,lng"
        radius = request.args.get("radius", default=50000, type=int)
        session_token = request.args.get("session_token")
        
        if not input_text:
            return {"message": "Input parameter is required for autocomplete"}, 400
        
        try:
            # Parse location if provided
            location_tuple = None
            if location:
                try:
                    lat, lng = location.split(",")
                    location_tuple = (float(lat), float(lng))
                except ValueError:
                    return {"message": "Invalid location format. Use 'latitude,longitude'"}, 400
            
            # Get autocomplete suggestions
            suggestions = google_maps_service.autocomplete_places(
                input_text=input_text,
                location=location_tuple,
                radius=radius,
                session_token=session_token,
                types=['establishment']  # Focus on establishments/stores
            )
            
            return {"suggestions": suggestions}, 200
            
        except ConnectionError as ce:
            logger.error(f"Google Maps connection error: {ce}")
            return {"message": "Google Maps service unavailable"}, 503
        except Exception as e:
            logger.error(f"Error in store autocomplete: {e}")
            return {"message": "An error occurred during autocomplete"}, 500