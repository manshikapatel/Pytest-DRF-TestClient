import pytest
from rest_framework import status
from app1.models import Task
from datetime import datetime

# Assuming your BASE_URL is defined at the top of your test file
BASE_URL = '/api/tasks/' 

# Mark all tests in this module as requiring database access
pytestmark = pytest.mark.django_db

# --- Fixtures for Setup ---

@pytest.fixture
def task_data():
    """Returns a dictionary of valid data for creating a Task."""
    return {
        "title": "Buy groceries",
        "description": "Milk, eggs, and bread.",
        "completed": False
    }

@pytest.fixture
def create_task(task_data):
    """Fixture to create and return a Task object directly in the database."""
    # This automatically uses the task_data fixture
    return Task.objects.create(**task_data)

@pytest.fixture
def api_client(client):
    """
    Fixture for the DRF TestClient (provided by pytest-django's 'client' fixture).
    Renamed for clarity as an API client.
    """
    # 'client' is the default fixture provided by pytest-django for API testing
    return client

# --- Tests (CRUD) ---

# LIST (GET)
def test_task_list_empty(api_client):
    """Test retrieving an empty list of tasks."""
    response = api_client.get(BASE_URL)
    assert response.status_code == status.HTTP_200_OK
    assert response.json() == []

# CREATE (POST)
def test_task_create_success(api_client, task_data):
    """Test creating a new task successfully."""
    response = api_client.post(BASE_URL, task_data, format='json')
    assert response.status_code == status.HTTP_201_CREATED
    assert Task.objects.count() == 1
    
def test_task_create_invalid_data(api_client):
    """Test creating a task with missing required fields (title)."""
    invalid_data = {"description": "Missing title"}
    response = api_client.post(BASE_URL, invalid_data, format='json')
    assert response.status_code == status.HTTP_400_BAD_REQUEST
    assert 'title' in response.json()

# RETRIEVE (GET detail)
def test_task_retrieve_success(api_client, create_task):
    """Test retrieving a single task by ID."""
    url = f'{BASE_URL}{create_task.id}/'
    response = api_client.get(url)
    assert response.status_code == status.HTTP_200_OK
    data = response.json()
    assert data['id'] == create_task.id

# UPDATE (PUT/PATCH detail)
def test_task_update_partial(api_client, create_task):
    """Test partial update (PATCH) of a task."""
    url = f'{BASE_URL}{create_task.id}/'
    partial_data = {"completed": True}
    
    response = api_client.patch(url, partial_data, format='json',content_type='application/json')
    assert response.status_code == status.HTTP_200_OK
    
    # Verify the change in the database
    updated_task = Task.objects.get(id=create_task.id)
    assert updated_task.completed is True

# DELETE (DELETE detail)
def test_task_delete_success(api_client, create_task):
    """Test successful deletion of a task."""
    assert Task.objects.count() == 1
    url = f'{BASE_URL}{create_task.id}/'
    response = api_client.delete(url)
    assert response.status_code == status.HTTP_204_NO_CONTENT
    
    # Verify the task is removed from the database
    assert Task.objects.count() == 0
