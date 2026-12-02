import sys
from pathlib import Path

import pytest

repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from main import app
from Src.Logics.storage_manager import storage_manager


class test_api_settings:
    """
    Интеграционные тесты эндпоинтов настроек приложения
    """

    @pytest.fixture(autouse=True)
    def setup_client(self):
        """
        Подготовка клиента REST API и первичных данных хранилища
        """
        app.testing = True
        self.client = app.test_client()
        self.storage = storage_manager()
        self.storage.clear()
        self.storage.first_start()

    def test_success_get_settings_api(self):
        """
        <summary>
        Получение настроек отдаёт организацию, дату блокировки и формат ответа.
        </summary>
        """
        # Действие
        response = self.client.get("/api/settings")

        # Проверка
        assert response.status_code == 200
        data = response.get_json()
        assert "company" in data
        assert "block_date" in data
        assert "response_format" in data

    def test_success_post_block_date_api(self):
        """
        <summary>
        Смена даты блокировки через POST подтверждается повторным чтением настроек.
        </summary>
        """
        # Действие
        response = self.client.post("/api/settings/block-date", json={"block_date": "2026-11-05"})

        # Проверка
        assert response.status_code == 200
        assert response.get_json()["block_date"] == "2026-11-05"
        repeated = self.client.get("/api/settings")
        assert repeated.get_json()["block_date"] == "2026-11-05"

    def test_success_post_block_date_api_clear(self):
        """
        <summary>
        Пустая строка снимает блокировку и отдаётся пустой строкой.
        </summary>
        """
        # Подготовка
        self.client.post("/api/settings/block-date", json={"block_date": "2026-11-05"})

        # Действие
        response = self.client.post("/api/settings/block-date", json={"block_date": ""})

        # Проверка
        assert response.status_code == 200
        assert response.get_json()["block_date"] == ""

    def test_fail_post_block_date_api_invalid(self):
        """
        <summary>
        Некорректная календарная дата отклоняется с кодом 400.
        </summary>
        """
        # Действие
        response = self.client.post("/api/settings/block-date", json={"block_date": "2026-13-45"})

        # Проверка
        assert response.status_code == 400

    def test_fail_post_block_date_api_missing_field(self):
        """
        <summary>
        Тело запроса без ключа block_date отклоняется с кодом 400.
        </summary>
        """
        # Действие
        response = self.client.post("/api/settings/block-date", json={})

        # Проверка
        assert response.status_code == 400

    def test_fail_post_block_date_api_not_object(self):
        """
        <summary>
        Тело запроса в виде массива вместо объекта отклоняется с кодом 400.
        </summary>
        """
        # Действие
        response = self.client.post("/api/settings/block-date", json=["2026-11-05"])

        # Проверка
        assert response.status_code == 400
