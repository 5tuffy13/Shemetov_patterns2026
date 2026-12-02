import datetime

import pytest

from Src.Core.validator import argument_exception
from Src.Models.balance_model import balance_model
from Src.Models.nomenclature_group_model import nomenclature_group_model
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.storage_model import storage_model


class test_balance_model:
    """
    Проверки инвариантов модели остатка номенклатуры на складе
    """

    def _build_domain(self):
        """
        Подготовка склада, номенклатуры и единицы измерения для остатка
        """
        group = nomenclature_group_model("Сырье и бакалея")
        unit = range_model.create_kilogramm()
        warehouse = storage_model("Главный склад", "г. Красноярск, ул. Ленина, д. 1")
        nomenclature = nomenclature_model(
            "Мука пшеничная",
            "Мука пшеничная хлебопекарная высший сорт",
            group,
            unit,
        )
        return warehouse, nomenclature, unit

    def test_success_balance_model_create(self):
        """
        <summary>
        Фабричный метод остатка заполняет номенклатуру, склад, единицу измерения,
        количество и дату расчёта.
        </summary>
        """
        # Подготовка
        warehouse, nomenclature, unit = self._build_domain()
        period = datetime.datetime(2026, 11, 5, 0, 0, 0)

        # Действие
        balance = balance_model.create(nomenclature, warehouse, unit, 50000.0, period)

        # Проверка
        assert balance.nomenclature is nomenclature
        assert balance.storage is warehouse
        assert balance.range is unit
        assert balance.quantity == 50000.0
        assert balance.period == period

    def test_success_balance_model_negative_quantity(self):
        """
        <summary>
        Отрицательный остаток допустим: списание может превысить поступление.
        </summary>
        """
        # Подготовка
        warehouse, nomenclature, unit = self._build_domain()
        period = datetime.datetime(2026, 11, 5, 0, 0, 0)

        # Действие
        balance = balance_model.create(nomenclature, warehouse, unit, -12000.0, period)

        # Проверка
        assert balance.quantity == -12000.0

    def test_fail_balance_model_invalid_storage_type(self):
        """
        <summary>
        Склад, переданный строкой вместо модели склада, отклоняется валидатором.
        </summary>
        """
        # Подготовка
        _, nomenclature, unit = self._build_domain()
        period = datetime.datetime(2026, 11, 5, 0, 0, 0)

        # Действие и Проверка
        with pytest.raises(argument_exception):
            balance_model.create(nomenclature, "Главный склад", unit, 1000.0, period)

    def test_fail_balance_model_invalid_period_type(self):
        """
        <summary>
        Дата расчёта остатка должна быть моментом времени, строка отклоняется.
        </summary>
        """
        # Подготовка
        warehouse, nomenclature, unit = self._build_domain()

        # Действие и Проверка
        with pytest.raises(argument_exception):
            balance_model.create(nomenclature, warehouse, unit, 1000.0, "2026-11-05")

    def test_fail_balance_model_empty_nomenclature(self):
        """
        <summary>
        Остаток без номенклатуры невозможен: ключ остатка составной.
        </summary>
        """
        # Подготовка
        warehouse, _, unit = self._build_domain()
        period = datetime.datetime(2026, 11, 5, 0, 0, 0)

        # Действие и Проверка
        with pytest.raises(argument_exception):
            balance_model.create(None, warehouse, unit, 1000.0, period)
