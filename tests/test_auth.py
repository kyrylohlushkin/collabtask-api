def test_register_user(client):
    response = client.post(
        '/auth/register',
        json={
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password': 'testpassword'
        }
    )

    assert response.status_code in [201, 409]


def test_login_user(client):
    response = client.post(
        '/auth/login',
        json={
            'username': 'testuser',
            'password': 'testpassword'
        }
    )

    assert response.status_code == 200

    data = response.json()
    assert 'access_token' in data
    assert data['token_type'] == 'bearer'

