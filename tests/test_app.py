from http import HTTPStatus


def test_home_page_shows_api_reference(client):
    response = client.get('/')

    assert response.status_code == HTTPStatus.OK
    assert response.headers['content-type'].startswith('text/html')
    assert '/openapi.json' in response.text


def test_home_page_is_not_in_api_docs(client):
    assert '/' not in client.get('/openapi.json').json()['paths']


def test_every_route_has_a_custom_summary(client):
    paths = client.get('/openapi.json').json()['paths']
    summaries = [
        route['summary'] for path in paths.values() for route in path.values()
    ]

    assert 'Entrar' in summaries
    assert not [text for text in summaries if text.istitle() and ' ' in text]
