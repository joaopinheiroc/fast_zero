from http import HTTPStatus

from fastapi.testclient import TestClient

from fast_zero.app import app


def test_root_deve_retornar_ola_mundo():
    cliente = TestClient(app)

    response = cliente.get('/')

    assert response.status_code == HTTPStatus.OK
    assert response.json() == {'message': 'Olá mundo!'}


def test_world_deve_retornar_html():
    cliente = TestClient(app)

    response = cliente.get('/world')

    assert response.status_code == HTTPStatus.OK
    assert '<h1>Olá Mundo </h1>' in response.text
