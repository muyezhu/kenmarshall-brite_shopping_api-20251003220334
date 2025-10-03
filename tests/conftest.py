import sys
from unittest.mock import MagicMock

# Provide lightweight mocks for heavy optional dependencies before the app imports them
mock_ai_service = MagicMock()
mock_ai_service.generate_embedding.return_value = [0.1] * 768
mock_ai_service.search_similar.return_value = ([], [[]])

sys.modules.setdefault("app.services.ai_service", MagicMock(ai_service=mock_ai_service))
sys.modules.setdefault("faiss", MagicMock())
sys.modules.setdefault("sentence_transformers", MagicMock())
sys.modules.setdefault("app.services.google_maps_service", MagicMock())
