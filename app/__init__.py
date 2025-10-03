
from flask import Flask
from flask_restful import Api
from .resources.product_resource import ProductResource
from .resources.product_check_resource import ProductCheckResource
from .resources.store_resource import StoreResource
from .resources.store_search_resource import StoreSearchResource
from .resources.store_autocomplete_resource import StoreAutocompleteResource
from .resources.place_details_resource import PlaceDetailsResource
from .services.logger_service import logger



def create_app(flask_env):
    app = Flask(__name__)
    logger.info(f"Starting app in {flask_env} environment.")

    api = Api(app)

    # - map http routes to resources
    api.add_resource(ProductResource, "/products", "/products/<string:product_id>")
    api.add_resource(ProductCheckResource, "/products/check")
    api.add_resource(StoreResource, "/stores")
    api.add_resource(StoreSearchResource, "/stores/search")
    api.add_resource(StoreAutocompleteResource, "/stores/autocomplete")
    api.add_resource(PlaceDetailsResource, "/places/details")

    return app
