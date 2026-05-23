import sqlite3
import os
import pytest
from registration.registration import create_db, add_user, authenticate_user, display_users

@pytest.fixture(scope="module")
def setup_database():
    """Фикстура для настройки базы данных перед тестами и её очистки после."""
    create_db()
    yield
    try:
        os.remove('users.db')
    except PermissionError:
        pass

@pytest.fixture
def connection():
    """Фикстура для получения соединения с базой данных и его закрытия после теста."""
    conn = sqlite3.connect('users.db')
    yield conn
    conn.close()

def test_create_db(setup_database, connection):
    """Тест создания базы данных и таблицы пользователей."""
    cursor = connection.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users';")
    table_exists = cursor.fetchone()
    assert table_exists, "Таблица 'users' должна существовать в базе данных."

def test_add_new_user(setup_database, connection):
    """Тест добавления нового пользователя."""
    add_user('testuser', 'testuser@example.com', 'password123')
    cursor = connection.cursor()
    cursor.execute("SELECT * FROM users WHERE username='testuser';")
    user = cursor.fetchone()
    assert user, "Пользователь должен быть добавлен в базу данных."

def test_add_existing_user(setup_database):
    """Тест добавления пользователя с существующим логином."""
    add_user('existinguser', 'existing@example.com', 'password123')
    with pytest.raises(Exception) as excinfo:  # или специфичное исключение, если оно есть
        add_user('existinguser', 'another@example.com', 'password456')
    assert "UNIQUE constraint failed: users.username" in str(excinfo.value)

def test_authenticate_success(setup_database):
    """Тест успешной аутентификации пользователя."""
    add_user('authuser', 'authuser@example.com', 'password123')
    result = authenticate_user('authuser', 'password123')
    assert result is True, "Аутентификация должна быть успешной."

def test_authenticate_nonexistent_user(setup_database):
    """Тест аутентификации несуществующего пользователя."""
    result = authenticate_user('nonexistent', 'password123')
    assert result is False, "Аутентификация несуществующего пользователя должна быть неуспешной."

def test_authenticate_wrong_password(setup_database):
    """Тест аутентификации пользователя с неправильным паролем."""
    add_user('wrongpassuser', 'wrongpass@example.com', 'correctpass')
    result = authenticate_user('wrongpassuser', 'wrongpass')
    assert result is False, "Аутентификация с неправильным паролем должна быть неуспешной."

def test_display_users(setup_database):
    """Тест отображения списка пользователей."""
    add_user('user1', 'user1@example.com', 'pass1')
    add_user('user2', 'user2@example.com', 'pass2')
    users = display_users()
    assert len(users) == 2, "Должно быть 2 пользователя в списке."