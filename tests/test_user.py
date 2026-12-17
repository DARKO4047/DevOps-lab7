from collections.abc import Generator
import pytest
from fastapi.testclient import TestClient

from user_backend.__main__ import app
from user_backend.db.initdb import initdb

# Создаём таблицы в БД (обработчик startup в тестах не вызывается)
initdb()

client = TestClient(app)

BASE_URL = "/api/v1/users"


def create_user(name: str = "Test User", age: int = 25, male: bool = True) -> int:
    response = client.post(
        f"{BASE_URL}/",
        json={"name": name, "age": age, "male": male},
    )
    assert response.status_code == 201
    return int(response.json())


def delete_user(user_id: int) -> None:
    client.delete(BASE_URL, params={"user_id": user_id})


@pytest.fixture
def user_id() -> Generator[int, None, None]:
    """Создаёт пользователя перед тестом и удаляет его после"""
    uid = create_user("Ivan Ivanov", 30, True)
    yield uid
    delete_user(uid)


def test_get_existed_user(user_id: int) -> None:
    """Получение существующего пользователя"""
    response = client.get(f"{BASE_URL}/{user_id}")

    assert response.status_code == 200
    assert response.json() == {
        "id": user_id,
        "name": "Ivan Ivanov",
        "age": 30,
        "male": True,
    }


def test_get_unexisted_user() -> None:
    """Получение несуществующего пользователя"""
    uid = create_user()
    delete_user(uid)

    response = client.get(f"{BASE_URL}/{uid}")

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_get_all_users(user_id: int) -> None:
    """Получение списка пользователей содержит созданного пользователя"""
    response = client.get(f"{BASE_URL}/")

    assert response.status_code == 200
    ids = [user["id"] for user in response.json()]
    assert user_id in ids


def test_create_user_with_valid_data() -> None:
    """Создание пользователя с корректными данными"""
    data = {"name": "Alex Smith", "age": 40, "male": False}

    response = client.post(f"{BASE_URL}/", json=data)

    assert response.status_code == 201
    created_id = response.json()
    assert isinstance(created_id, int)

    get_response = client.get(f"{BASE_URL}/{created_id}")

    assert get_response.status_code == 200
    assert get_response.json() == {
        "id": created_id,
        "name": data["name"],
        "age": data["age"],
        "male": data["male"],
    }

    delete_user(created_id)


def test_create_user_without_age() -> None:
    """Создание пользователя без обязательного поля age"""
    response = client.post(f"{BASE_URL}/", json={"name": "No Age"})

    assert response.status_code == 422


def test_update_user_name(user_id: int) -> None:
    """Изменение имени существующего пользователя"""
    response = client.put(
        f"{BASE_URL}/{user_id}",
        json={"name": "Petr Updated"},
    )

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(f"{BASE_URL}/{user_id}")

    assert get_response.status_code == 200
    assert get_response.json()["name"] == "Petr Updated"
    assert get_response.json()["age"] == 30


def test_update_unexisted_user() -> None:
    """Изменение несуществующего пользователя"""
    uid = create_user()
    delete_user(uid)

    response = client.put(f"{BASE_URL}/{uid}", json={"name": "Ghost"})

    assert response.status_code == 404
    assert response.json() == {"detail": "User not found"}


def test_delete_user(user_id: int) -> None:
    """Удаление пользователя"""
    response = client.delete(BASE_URL, params={"user_id": user_id})

    assert response.status_code == 204
    assert response.content == b""

    get_response = client.get(f"{BASE_URL}/{user_id}")

    assert get_response.status_code == 404
