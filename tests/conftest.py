import pytest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../worker-service')))
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../webhook-service')))

@pytest.fixture
def mock_pr_payload():
    import json
    with open(os.path.join(os.path.dirname(__file__), 'fixtures/sample_pr_payload.json')) as f:
        return json.load(f)
