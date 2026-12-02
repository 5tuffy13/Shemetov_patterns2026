import pytest

from Src.Core.validator import argument_exception
from Src.Logics.balance_service import balance_service
from Src.Logics.storage_manager import storage_manager


class test_balance_service:
    """
    Проверки расчёта остатков номенклатуры на выбранную дату
    """

    @pytest.fixture(autouse=True)
    def setup_storage(self):
        """
        Подготовка хранилища с первичными складскими данными
        """
        self.storage = storage_manager()
        self.storage.clear()
        self.storage.first_start()
        self.service = balance_service(self.storage)

    def _find_balance(self, items, nomenclature_name: str):
        """
        Поиск остатка по наименованию номенклатуры
        """
        return next((item for item in items if item.nomenclature.name == nomenclature_name), None)

    def test_success_balance_calculate_without_block_date(self):
        """
        <summary>
        Без даты блокировки остаток считается на текущую дату:
        по муке 50000 приход минус 12000 расход дают 38000 грамм.
        </summary>
        """
        # Действие
        items = self.service.calculate()

        # Проверка
        flour = self._find_balance(items, "Мука пшеничная")
        assert flour is not None
        assert flour.quantity == 38000.0

    def test_success_balance_calculate_on_block_date(self):
        """
        <summary>
        На дату блокировки 2026-11-05 учитываются только движения до этой даты:
        мука 50000, сахар 20000.
        </summary>
        """
        # Действие
        items = self.service.calculate("2026-11-05")

        # Проверка
        assert self._find_balance(items, "Мука пшеничная").quantity == 50000.0
        assert self._find_balance(items, "Сахар").quantity == 20000.0

    def test_success_balance_calculate_before_first_transaction(self):
        """
        <summary>
        Дата раньше первого движения даёт пустой перечень остатков.
        </summary>
        """
        # Действие
        items = self.service.calculate("2026-10-31")

        # Проверка
        assert items == []

    def test_success_balance_calculate_groups_by_storage_nomenclature_range(self):
        """
        <summary>
        Остатки группируются по складу, номенклатуре и единице измерения:
        на 2026-11-05 в первичных данных четыре группы.
        </summary>
        """
        # Действие
        items = self.service.calculate("2026-11-05")

        # Проверка
        assert len(items) == 4
        keys = {(item.storage.id, item.nomenclature.id, item.range.id) for item in items}
        assert len(keys) == 4

    def test_success_balance_calculate_stores_cache(self):
        """
        <summary>
        Результат расчёта сохраняется в кэше остатков хранилища.
        </summary>
        """
        # Действие
        items = self.service.calculate("2026-11-05")

        # Проверка
        assert len(self.storage.balances) == len(items)
        assert self.storage.balances[0].period == items[0].period

    def test_fail_balance_calculate_invalid_date(self):
        """
        <summary>
        Некорректная строка даты расчёта отклоняется валидатором.
        </summary>
        """
        # Действие и Проверка
        with pytest.raises(argument_exception):
            self.service.calculate("not-a-date")

    def test_success_balance_related_nomenclature(self):
        """
        <summary>
        Связь с остатками определяется по номенклатуре: мука присутствует
        в рассчитанных остатках, готовая пицца — нет.
        </summary>
        """
        # Подготовка
        self.service.calculate("2026-11-05")
        flour = self.storage.get_nomenclature("Мука пшеничная")
        pizza = self.storage.get_nomenclature("Пицца Пепперони")

        # Действие
        flour_related = self.service.is_related(flour)
        pizza_related = self.service.is_related(pizza)

        # Проверка
        assert flour_related is True
        assert pizza_related is False
