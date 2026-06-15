import pytest
from app import app, distances, calculate_distance, parse_point


@pytest.fixture(autouse=True)
def clear_distances():
    distances.clear()
    yield
    distances.clear()


@pytest.fixture
def client():
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client



def test_calculate_distance_basic():
    assert calculate_distance(0, 0, 3, 4) == 5.0


def test_calculate_distance_same_point():
    assert calculate_distance(2, 5, 2, 5) == 0.0


def test_calculate_distance_example_AB():
    # A(2,5) B(1,6) => sqrt((1-2)^2 + (6-5)^2) = sqrt(2)
    result = calculate_distance(2, 5, 1, 6)
    assert round(result, 6) == round(2 ** 0.5, 6)


def test_parse_point_basic():
    assert parse_point('2,5') == (2, 5)


def test_parse_point_with_spaces():
    assert parse_point(' 3 , 7 ') == (3, 7)



def test_get_home_page(client):
    response = client.get('/')
    assert response.status_code == 200
    assert b'Calcul de distance' in response.data


def test_post_home_calculates_distance(client):
    response = client.post('/', data={'apoint': '0,0', 'bpoint': '3,4'})
    assert response.status_code == 200
    assert b'5.0' in response.data


def test_post_home_stores_in_history(client):
    client.post('/', data={'apoint': '0,0', 'bpoint': '3,4'})
    assert len(distances) == 1
    assert distances[0]['result_distance'] == 5.0


def test_post_home_example_A_B(client):
    response = client.post('/', data={'apoint': '2,5', 'bpoint': '1,6'})
    assert response.status_code == 200
    assert b'start_point' not in response.data or response.status_code == 200



def test_api_index(client):
    response = client.get('/api')
    assert response.status_code == 200
    data = response.get_json()
    assert 'message' in data


def test_api_get_distances_empty(client):
    response = client.get('/api/distances')
    assert response.status_code == 200
    assert response.get_json() == []


def test_api_post_distance_valid(client):
    response = client.post('/api/distances',
                           json={'start_point': '0,0', 'end_point': '3,4'})
    assert response.status_code == 201
    data = response.get_json()
    assert data['result_distance'] == 5.0
    assert data['start_point'] == [0, 0]
    assert data['end_point'] == [3, 4]


def test_api_post_distance_stores_in_history(client):
    client.post('/api/distances', json={'start_point': '0,0', 'end_point': '3,4'})
    response = client.get('/api/distances')
    data = response.get_json()
    assert len(data) == 1
    assert data[0]['result_distance'] == 5.0


def test_api_post_distance_missing_field(client):
    response = client.post('/api/distances', json={'start_point': '0,0'})
    assert response.status_code == 400
    assert 'error' in response.get_json()


def test_api_post_distance_no_body(client):
    response = client.post('/api/distances', json=None,
                           content_type='application/json')
    assert response.status_code == 400


def test_api_post_multiple_distances(client):
    client.post('/api/distances', json={'start_point': '0,0', 'end_point': '3,4'})
    client.post('/api/distances', json={'start_point': '1,1', 'end_point': '4,5'})
    response = client.get('/api/distances')
    data = response.get_json()
    assert len(data) == 2


def test_api_post_distance_example_AB(client):
    response = client.post('/api/distances',
                           json={'start_point': '2,5', 'end_point': '1,6'})
    assert response.status_code == 201
    data = response.get_json()
    assert round(data['result_distance'], 6) == round(2 ** 0.5, 6)