from http import HTTPStatus

import pytest
from freezegun import freeze_time
from jwt import encode


def test_get_token(client, user):
    response = client.post(
        '/auth/token',
        data={'username': user.email, 'password': user.clean_password},
    )

    token = response.json()
    assert response.status_code == HTTPStatus.OK
    assert token['token_type'] == 'Bearer'
    assert 'access_token' in token


def test_token_expired_after_time(client, user):
    with freeze_time('2006-01-09 12:00:00'):
        response = client.post(
            '/auth/token',
            data={'username': user.email, 'password': user.clean_password},
        )
        assert response.status_code == HTTPStatus.OK
        token = response.json()['access_token']

    with freeze_time('2023-07-14 12:31:00'):
        response = client.put(
            f'/users/{user.id}',
            headers={'Authorization': f'Bearer {token}'},
            json={
                'username': 'wrongwrong',
                'email': 'wrong@wrong.com',
                'password': 'wrong',
            },
        )
        assert response.status_code == HTTPStatus.UNAUTHORIZED
        assert response.json() == {'detail': 'Could not validate credentials'}


def test_token_wrong_password(client, user):
    response = client.post(
        '/auth/token',
        data={'username': user.email, 'password': 'wrong_password'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Incorrect email or Password'}


def test_token_inexistent_user(client):
    response = client.post(
        '/auth/token',
        data={'username': 'no_user@no_domain.com', 'password': 'testtest'},
    )
    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Incorrect email or Password'}


def test_get_token_returns_refresh_token(client, user):
    response = client.post(
        '/auth/token',
        data={'username': user.email, 'password': user.clean_password},
    )

    assert response.status_code == HTTPStatus.OK
    assert 'refresh_token' in response.json()


def test_refresh_token_returns_working_access_token(
    client, user, refresh_token
):
    response = client.post(
        '/auth/refresh_token', json={'refresh_token': refresh_token}
    )

    assert response.status_code == HTTPStatus.OK
    data = response.json()
    assert data['token_type'] == 'Bearer'

    response = client.get(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {data["access_token"]}'},
    )
    assert response.status_code == HTTPStatus.OK


def test_refresh_token_works_after_access_token_expires(client, user):
    with freeze_time('2023-07-14 12:00:00'):
        response = client.post(
            '/auth/token',
            data={'username': user.email, 'password': user.clean_password},
        )
        tokens = response.json()

    with freeze_time('2023-07-20 12:00:00'):
        response = client.get(
            f'/users/{user.id}',
            headers={'Authorization': f'Bearer {tokens["access_token"]}'},
        )
        assert response.status_code == HTTPStatus.UNAUTHORIZED

        response = client.post(
            '/auth/refresh_token',
            json={'refresh_token': tokens['refresh_token']},
        )
        assert response.status_code == HTTPStatus.OK


def test_expired_refresh_token_is_rejected(client, user):
    with freeze_time('2023-07-14 12:00:00'):
        response = client.post(
            '/auth/token',
            data={'username': user.email, 'password': user.clean_password},
        )
        refresh_token = response.json()['refresh_token']

    with freeze_time('2023-07-21 12:01:00'):
        response = client.post(
            '/auth/refresh_token', json={'refresh_token': refresh_token}
        )
        assert response.status_code == HTTPStatus.UNAUTHORIZED
        assert response.json() == {'detail': 'Could not validate credentials'}


def test_access_token_cannot_be_used_to_refresh(client, token):
    response = client.post(
        '/auth/refresh_token', json={'refresh_token': token}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Could not validate credentials'}


def test_refresh_token_cannot_be_used_as_access_token(
    client, user, refresh_token
):
    response = client.get(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {refresh_token}'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Could not validate credentials'}


def test_unsigned_access_token_is_rejected(client, user):
    token = encode(
        {'sub': str(user.id), 'type': 'access'}, None, algorithm='none'
    )

    response = client.get(
        '/users/', headers={'Authorization': f'Bearer {token}'}
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Could not validate credentials'}


@pytest.mark.parametrize(
    'refresh_token',
    [
        'token-invalido',
        encode({'sub': '1', 'type': 'refresh'}, None, algorithm='none'),
        r'\ud800',
    ],
    ids=['malformed', 'unsigned', 'invalid-unicode'],
)
def test_invalid_refresh_token_is_rejected(client, refresh_token):
    response = client.post(
        '/auth/refresh_token',
        content=f'{{"refresh_token": "{refresh_token}"}}',
        headers={'Content-Type': 'application/json'},
    )

    assert response.status_code == HTTPStatus.UNAUTHORIZED
    assert response.json() == {'detail': 'Could not validate credentials'}


def test_refresh_token_keeps_its_owner_when_email_is_reused(
    client, user, token, refresh_token
):
    old_email = user.email
    client.put(
        f'/users/{user.id}',
        headers={'Authorization': f'Bearer {token}'},
        json={
            'username': user.username,
            'email': 'new@example.com',
            'password': user.clean_password,
        },
    )
    new_owner = client.post(
        '/users/',
        json={
            'username': 'newowner',
            'email': old_email,
            'password': 'secret',
        },
    ).json()

    response = client.post(
        '/auth/refresh_token', json={'refresh_token': refresh_token}
    )
    assert response.status_code == HTTPStatus.OK

    response = client.delete(
        f'/users/{new_owner["id"]}',
        headers={'Authorization': f'Bearer {response.json()["access_token"]}'},
    )
    assert response.status_code == HTTPStatus.FORBIDDEN
