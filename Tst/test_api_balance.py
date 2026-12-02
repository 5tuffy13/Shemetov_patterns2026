import datetime
import sys
from pathlib import Path

import pytest

repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from main import app
from Src.Logics.storage_manager import storage_manager


class test_api_balance:
    """
    Интеграционные тесты эндпоинтов остатков и блокировки складских операций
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

    def _set_block_date(self, value: str):
        """
        Установка даты блокировки через эндпоинт настроек
        """
        return self.client.post("/api/settings/block-date", json={"block_date": value})

    def _flour_quantity(self, payload):
        """
        Количество муки в ответе эндпоинта остатков
        """
        row = next(item for item in payload if item["nomenclature_name"] == "Мука пшеничная")
        return row["quantity"]

    def _transaction_by_date(self, period_date: datetime.date):
        """
        Поиск транзакции первичных данных по календарной дате проведения
        """
        return next(
            (item for item in self.storage.transactions if item.period.date() == period_date),
            None,
        )

    def test_success_get_balances_api(self):
        """
        <summary>
        Получение остатков на текущую дату возвращает непустой перечень,
        по муке 38000 грамм.
        </summary>
        """
        # Действие
        response = self.client.get("/api/balances")

        # Проверка
        assert response.status_code == 200
        payload = response.get_json()
        assert len(payload) > 0
        assert self._flour_quantity(payload) == 38000.0

    def test_success_get_balances_api_after_block_date(self):
        """
        <summary>
        После установки даты блокировки 2026-11-05 остаток по муке равен 50000 грамм.
        </summary>
        """
        # Подготовка
        self._set_block_date("2026-11-05")

        # Действие
        response = self.client.get("/api/balances")

        # Проверка
        assert response.status_code == 200
        assert self._flour_quantity(response.get_json()) == 50000.0

    def test_fail_update_locked_transaction_api(self):
        """
        <summary>
        Изменение транзакции закрытого периода отклоняется с кодом 409.
        </summary>
        """
        # Подготовка
        self._set_block_date("2026-11-05")
        locked = self._transaction_by_date(datetime.date(2026, 11, 1))

        # Действие
        response = self.client.put(
            f"/api/entities/transaction_model/{locked.id}",
            json={"name": "Изменённая транзакция"},
        )

        # Проверка
        assert response.status_code == 409
        assert "закрытый период" in response.get_json()["error"]

    def test_fail_delete_locked_transaction_api(self):
        """
        <summary>
        Удаление транзакции закрытого периода отклоняется с кодом 409.
        </summary>
        """
        # Подготовка
        self._set_block_date("2026-11-05")
        locked = self._transaction_by_date(datetime.date(2026, 11, 1))

        # Действие
        response = self.client.delete(f"/api/entities/transaction_model/{locked.id}")

        # Проверка
        assert response.status_code == 409

    def test_success_delete_transaction_api_after_block_date(self):
        """
        <summary>
        Удаление транзакции открытого периода выполняется успешно.
        </summary>
        """
        # Подготовка
        self._set_block_date("2026-11-05")
        opened = self._transaction_by_date(datetime.date(2026, 11, 10))

        # Действие
        response = self.client.delete(f"/api/entities/transaction_model/{opened.id}")

        # Проверка
        assert response.status_code == 200

    def test_fail_delete_nomenclature_api_related_to_balances(self):
        """
        <summary>
        Удаление номенклатуры, вошедшей в рассчитанные остатки, отклоняется с кодом 409.
        </summary>
        """
        # Подготовка
        self.client.get("/api/balances")
        flour = self.storage.get_nomenclature("Мука пшеничная")

        # Действие
        response = self.client.delete(f"/api/entities/nomenclature_model/{flour.id}")

        # Проверка
        assert response.status_code == 409
        assert "остатк" in response.get_json()["error"].lower()

    def test_fail_update_transaction_api_outside_locked_period(self):
        """
        <summary>
        Изменение транзакции открытого периода не блокируется датой блокировки.
        </summary>
        """
        # Подготовка
        self._set_block_date("2026-11-05")
        opened = self._transaction_by_date(datetime.date(2026, 11, 10))

        # Действие
        response = self.client.put(
            f"/api/entities/transaction_model/{opened.id}",
            json={"name": "Изменённая транзакция"},
        )

        # Проверка
        assert response.status_code != 409
