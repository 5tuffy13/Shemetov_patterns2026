import datetime

import pytest

from Src.Core.validator import argument_exception
from Src.Dtos.balance_dto import balance_dto
from Src.Models.balance_model import balance_model
from Src.Models.nomenclature_group_model import nomenclature_group_model
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.storage_model import storage_model


class test_balance_dto:
    """
    Проверки плоского представления остатка для REST API
    """

    def _build_balance(self, quantity: float = 50000.0):
        """
        Подготовка доменного остатка для сериализации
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
        period = datetime.datetime(2026, 11, 5, 0, 0, 0)
        return balance_model.create(nomenclature, warehouse, unit, quantity, period)

    def test_success_balance_dto_from_domain_model(self):
        """
        <summary>
        Структура передачи данных повторяет коды и наименования склада,
        номенклатуры, единицы измерения, количество и дату в ISO-формате.
        </summary>
        """
        # Подготовка
        balance = self._build_balance()

        # Действие
        dto = balance_dto().from_domain_model(balance)

        # Проверка
        assert dto.storage_id == balance.storage.id
        assert dto.storage_name == "Главный склад"
        assert dto.nomenclature_id == balance.nomenclature.id
        assert dto.nomenclature_name == "Мука пшеничная"
        assert dto.range_name == "килограмм"
        assert dto.quantity == 50000.0
        assert dto.period == "2026-11-05T00:00:00"

    def test_success_balance_dto_from_dict(self):
        """
        <summary>
        Структура передачи данных восстанавливается из плоского словаря.
        </summary>
        """
        # Подготовка
        data = {
            "storage_id": "storage-1",
            "storage_name": "Главный склад",
            "nomenclature_id": "nomenclature-1",
            "nomenclature_name": "Сахар",
            "range_name": "грамм",
            "quantity": 20000.0,
            "period": "2026-11-05T00:00:00",
        }

        # Действие
        dto = balance_dto().from_dict(data)

        # Проверка
        assert dto.storage_id == "storage-1"
        assert dto.nomenclature_name == "Сахар"
        assert dto.quantity == 20000.0
        assert dto.period == "2026-11-05T00:00:00"

    def test_success_balance_dto_to_dict_rounding(self):
        """
        <summary>
        Количество в словаре округляется до трёх знаков, дата передаётся строкой.
        </summary>
        """
        # Подготовка
        balance = self._build_balance(123.45678)
        dto = balance_dto().from_domain_model(balance)

        # Действие
        result = dto.to_dict()

        # Проверка
        assert result["quantity"] == 123.457
        assert result["period"] == "2026-11-05T00:00:00"
        assert result["storage_name"] == "Главный склад"

    def test_fail_balance_dto_from_dict_invalid_type(self):
        """
        <summary>
        Восстановление остатка из не-словаря отклоняется валидатором.
        </summary>
        """
        # Подготовка
        dto = balance_dto()

        # Действие и Проверка
        with pytest.raises(argument_exception):
            dto.from_dict(["storage_id", "nomenclature_id"])
