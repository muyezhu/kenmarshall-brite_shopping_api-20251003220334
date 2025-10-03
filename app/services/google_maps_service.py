import googlemaps
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

class GoogleMapsService:
    def __init__(self):
        # Initialize the Google Maps client with the API key
        api_key = os.getenv("GOOGLE_MAPS_API_KEY")
        if api_key == "mock_google_maps_key_for_testing_purposes_only":
            self.gmaps = None
        else:
            self.gmaps = googlemaps.Client(key=api_key)

    def find_store_by_address(self, address):
        """
        Finds a store location using the Google Maps API by address.
        :param address: The address of the store to search for.
        :return: A dictionary containing place_id, latitude, longitude, and formatted address.
        """
        if not self.gmaps:
            # Mock response or raise an error if testing requires this method
            raise ConnectionError("Google Maps client not initialized due to mock API key.")
        try:
            # Use the Geocoding API to find the location
            geocode_result = self.gmaps.geocode(address)
            if not geocode_result:
                raise ValueError(f"No location found for address: {address}")

            # Extract relevant data
            location = geocode_result[0]["geometry"]["location"]
            formatted_address = geocode_result[0]["formatted_address"]
            place_id = geocode_result[0]["place_id"]

            return {
                "place_id": place_id,
                "latitude": location["lat"],
                "longitude": location["lng"],
                "address": formatted_address
            }
        except Exception as e:
            raise ValueError(f"Error finding store by address: {e}")

    def find_store_by_name(self, name, location=None, radius=5000):
        """
        Finds up to 10 store locations using the Google Maps Places API by name.
        :param name: The name of the store to search for.
        :param location: Optional latitude and longitude tuple to narrow the search.
        :param radius: Search radius in meters (default: 5000).
        :return: A list of dictionaries containing name, place_id, latitude, longitude, and formatted address.
        """
        if not self.gmaps:
            # Mock response or raise an error if testing requires this method
            raise ConnectionError("Google Maps client not initialized due to mock API key.")
        try:
            # Use the Places API to find the store by name
            places_result = self.gmaps.places(name, location=location, radius=radius)
            if not places_result["results"]:
                raise ValueError(f"No store found with name: {name}")

            # Extract the top 10 results
            top_results = []
            for place in places_result["results"][:10]:
                location = place["geometry"]["location"]
                top_results.append({
                    "name": place["name"],
                    "place_id": place["place_id"],
                    "latitude": location["lat"],
                    "longitude": location["lng"],
                    "address": place.get("formatted_address", "Address not available")
                })

            return top_results
        except Exception as e:
            raise ValueError(f"Error finding store by name: {e}")
    
    def autocomplete_places(self, input_text, location=None, radius=50000, session_token=None, types=None):
        """
        Provides autocomplete suggestions for places using Google Places Autocomplete API.
        
        :param input_text: The text string on which to search
        :param location: Optional tuple of (latitude, longitude) to bias results
        :param radius: Search radius in meters (default: 50000)
        :param session_token: Optional session token for billing optimization
        :param types: Optional list of place types to filter results
        :return: List of autocomplete predictions
        """
        if not self.gmaps:
            raise ConnectionError("Google Maps client not initialized due to mock API key.")
        
        try:
            # Build the autocomplete request
            autocomplete_params = {
                "input_text": input_text,
                "radius": radius
            }
            
            if location:
                autocomplete_params["location"] = location
            
            if session_token:
                autocomplete_params["session_token"] = session_token
            
            if types:
                autocomplete_params["types"] = types
            
            # Use the Places Autocomplete API
            predictions = self.gmaps.places_autocomplete(**autocomplete_params)
            
            # Format the results for the mobile app
            suggestions = []
            for prediction in predictions:
                suggestions.append({
                    "place_id": prediction["place_id"],
                    "name": prediction.get("structured_formatting", {}).get("main_text", ""),
                    "description": prediction.get("description", ""),
                    "secondary_text": prediction.get("structured_formatting", {}).get("secondary_text", "")
                })
            
            return suggestions
            
        except Exception as e:
            raise ValueError(f"Error in autocomplete: {e}")
    
    def get_place_details(self, place_id, fields=None):
        """
        Gets detailed information about a place using its place_id.
        
        :param place_id: The Google Places place_id
        :param fields: Optional list of fields to return (for billing optimization)
        :return: Dictionary with place details
        """
        if not self.gmaps:
            raise ConnectionError("Google Maps client not initialized due to mock API key.")
        
        try:
            # Default fields if not specified
            if not fields:
                fields = ["name", "formatted_address", "geometry", "place_id", "types", "formatted_phone_number"]
            
            # Get place details
            place_result = self.gmaps.place(place_id=place_id, fields=fields)
            
            if not place_result or "result" not in place_result:
                raise ValueError(f"No details found for place_id: {place_id}")
            
            place = place_result["result"]
            
            # Format the response
            details = {
                "place_id": place_id,
                "name": place.get("name", ""),
                "address": place.get("formatted_address", ""),
                "phone": place.get("formatted_phone_number", "")
            }
            
            # Add location if available
            if "geometry" in place and "location" in place["geometry"]:
                location = place["geometry"]["location"]
                details["latitude"] = location.get("lat")
                details["longitude"] = location.get("lng")
            
            # Add types if available
            if "types" in place:
                details["types"] = place["types"]
            
            return details
            
        except Exception as e:
            raise ValueError(f"Error getting place details: {e}")
        
google_maps_service = GoogleMapsService()