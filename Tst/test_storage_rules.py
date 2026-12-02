import datetime

import pytest

from Src.Core.lock_exception import lock_exception
from Src.Core.validator import operation_exception
from Src.Logics.balance_service import balance_service
from Src.Logics.settings_manager import settings_manager
from Src.Logics.storage_manager import storage_manager
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.transaction_model import transaction_model


class test_storage_rules:
    """
    Проверки правил блокировки складских операций в хранилище
    """

    @pytest.fixture(autouse=True)
    def setup_storage(self):
        """
        Подготовка хранилища и менеджера настроек
        """
        self.storage = storage_manager()
        self.storage.clear()
        self.storage.first_start()
        self.settings = settings_manager()

    def _build_transaction(self, period: datetime.datetime, name: str, value: float = 1000.0):
        """
        Подготовка складской транзакции по муке на главном складе
        """
        return transaction_model(
            name=name,
            storage=self.storage.get_storage("Главный склад"),
            nomenclature=self.storage.get_nomenclature("Мука пшеничная"),
            range_item=self.storage.get_range("грамм"),
            value=value,
            period=period,
        )

    def _find_transaction(self, period_date: datetime.date):
        """
        Поиск транзакции первичных данных по календарной дате проведения
        """
        return next(
            (item for item in self.storage.transactions if item.period.date() == period_date),
            None,
        )

    def test_fail_add_transaction_storage_before_block_date(self):
        """
        <summary>
        Проведение транзакции в закрытый период запрещено правилом блокировки.
        </summary>
        """
        # Подготовка
        self.settings.settings.block_date = datetime.date(2026, 11, 5)
        transaction = self._build_transaction(
            datetime.datetime(2026, 11, 1, 9, 0, 0),
            "Поставка муки в закрытый период",
        )

        # Действие и Проверка
        with pytest.raises(lock_exception):
            self.storage.add_transaction(transaction)

    def test_success_add_transaction_storage_on_block_date(self):
        """
        <summary>
        Транзакция ровно на дату блокировки относится к открытому периоду.
        </summary>
        """
        # Подготовка
        self.settings.settings.block_date = datetime.date(2026, 11, 5)
        transaction = self._build_transaction(
            datetime.datetime(2026, 11, 5, 0, 0, 0),
            "Поставка муки в день блокировки",
        )

        # Действие
        self.storage.add_transaction(transaction)

        # Проверка
        assert transaction in self.storage.transactions

    def test_fail_update_transaction_storage_before_block_date(self):
        """
        <summary>
        Изменение транзакции закрытого периода запрещено.
        </summary>
        """
        # Подготовка
        self.settings.settings.block_date = datetime.date(2026, 11, 5)
        locked = self._find_transaction(datetime.date(2026, 11, 1))

        # Действие и Проверка
        with pytest.raises(lock_exception):
            self.storage.update(self.storage.transaction_key(), locked.id, locked)

    def test_fail_update_transaction_storage_into_locked_period(self):
        """
        <summary>
        Перенос транзакции из открытого периода в закрытый запрещён.
        </summary>
        """
        # Подготовка
        self.settings.settings.block_date = datetime.date(2026, 11, 5)
        opened = self._find_transaction(datetime.date(2026, 11, 10))
        moved = transaction_model(
            name=opened.name,
            storage=opened.storage,
            nomenclature=opened.nomenclature,
            range_item=opened.range,
            value=1000.0,
            period=datetime.datetime(2026, 11, 1, 9, 0, 0),
        )
        moved.id = opened.id

        # Действие и Проверка
        with pytest.raises(lock_exception):
            self.storage.update(self.storage.transaction_key(), opened.id, moved)

    def test_success_update_transaction_storage_after_block_date(self):
        """
        <summary>
        Изменение транзакции открытого периода не блокируется.
        </summary>
        """
        # Подготовка
        self.settings.settings.block_date = datetime.date(2026, 11, 5)
        opened = self._find_transaction(datetime.date(2026, 11, 10))
        moved = transaction_model(
            name=opened.name,
            storage=opened.storage,
            nomenclature=opened.nomenclature,
            range_item=opened.range,
            value=2000.0,
            period=datetime.datetime(2026, 11, 20, 9, 0, 0),
        )
        moved.id = opened.id

        # Действие
        self.storage.update(self.storage.transaction_key(), opened.id, moved)

        # Проверка
        updated = self.storage.get_by_id(self.storage.transaction_key(), opened.id)
        assert updated.period == datetime.datetime(2026, 11, 20, 9, 0, 0)

    def test_fail_delete_transaction_storage_before_block_date(self):
        """
        <summary>
        Удаление транзакции закрытого периода запрещено на уровне проверки и операции.
        </summary>
        """
        # Подготовка
        self.settings.settings.block_date = datetime.date(2026, 11, 5)
        locked = self._find_transaction(datetime.date(2026, 11, 1))

        # Действие
        allowed, reason = self.storage.can_delete(self.storage.transaction_key(), locked.id)

        # Проверка
        assert allowed is False
        assert "закрытый период" in reason
        with pytest.raises(operation_exception):
            self.storage.delete(self.storage.transaction_key(), locked.id)

    def test_success_delete_transaction_storage_after_block_date(self):
        """
        <summary>
        Удаление транзакции открытого периода разрешено.
        </summary>
        """
        # Подготовка
        self.settings.settings.block_date = datetime.date(2026, 11, 5)
        opened = self._find_transaction(datetime.date(2026, 11, 10))

        # Действие
        allowed, _ = self.storage.can_delete(self.storage.transaction_key(), opened.id)
        deleted = self.storage.delete(self.storage.transaction_key(), opened.id)

        # Проверка
        assert allowed is True
        assert deleted is True

    def test_fail_delete_nomenclature_storage_related_to_balances(self):
        """
        <summary>
        Номенклатура, вошедшая в рассчитанные остатки, защищена от удаления.
        </summary>
        """
        # Подготовка
        balance_service(self.storage).calculate("2026-11-05")
        flour = self.storage.get_nomenclature("Мука пшеничная")

        # Действие
        allowed, reason = self.storage.can_delete(self.storage.nomenclature_key(), flour.id)

        # Проверка
        assert allowed is False
        assert "остатк" in reason.lower()
        with pytest.raises(operation_exception):
            self.storage.delete(self.storage.nomenclature_key(), flour.id)

    def test_success_delete_nomenclature_storage_without_balances(self):
        """
        <summary>
        Номенклатура вне рассчитанных остатков удаляется без блокировки.
        </summary>
        """
        # Подготовка
        balance_service(self.storage).calculate("2026-11-05")
        new_nomenclature = nomenclature_model(
            "Перец чёрный молотый",
            "Перец чёрный молотый",
            self.storage.get_group("Сырье и бакалея"),
            self.storage.get_range("грамм"),
        )
        self.storage.add(self.storage.nomenclature_key(), new_nomenclature)

        # Действие
        deleted = self.storage.delete(self.storage.nomenclature_key(), new_nomenclature.id)

        # Проверка
        assert deleted is True
        assert self.storage.get_nomenclature("Перец чёрный молотый") is None

    def test_fail_delete_storage_storage_related_to_balances(self):
        """
        <summary>
        Склад, по которому рассчитаны остатки, защищён от удаления.
        </summary>
        """
        # Подготовка
        balance_service(self.storage).calculate("2026-11-05")
        warehouse = self.storage.get_storage("Главный склад")

        # Действие
        allowed, reason = self.storage.can_delete(self.storage.storage_key(), warehouse.id)

        # Проверка
        assert allowed is False
        assert "остатк" in reason.lower()

    def test_success_transaction_rules_without_block_date(self):
        """
        <summary>
        Без установленной даты блокировки проведение, изменение и удаление транзакций разрешены.
        </summary>
        """
        # Подготовка
        transaction = self._build_transaction(
            datetime.datetime(2026, 11, 1, 12, 0, 0),
            "Поставка муки без блокировки",
        )

        # Действие
        self.storage.add_transaction(transaction)

        # Проверка
        assert transaction in self.storage.transactions
