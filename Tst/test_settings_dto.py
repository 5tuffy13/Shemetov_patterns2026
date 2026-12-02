import datetime

import pytest

from Src.Core.validator import argument_exception
from Src.Dtos.settings_dto import settings_dto
from Src.Models.settings_model import settings_model


class test_settings_dto:
    """
    Проверки представления даты блокировки в структуре передачи данных настроек
    """

    def test_success_settings_dto_from_domain_model_block_date(self):
        """
        <summary>
        Дата блокировки модели переносится в структуру передачи данных строкой ISO.
        </summary>
        """
        # Подготовка
        model = settings_model()
        model.block_date = datetime.date(2026, 11, 5)

        # Действие
        dto = settings_dto().from_domain_model(model)

        # Проверка
        assert dto.block_date == "2026-11-05"

    def test_success_settings_dto_from_dict_block_date(self):
        """
        <summary>
        Дата блокировки восстанавливается из словаря настроек.
        </summary>
        """
        # Подготовка
        data = {"block_date": "2026-11-05"}

        # Действие
        dto = settings_dto().from_dict(data)

        # Проверка
        assert dto.block_date == "2026-11-05"

    def test_success_settings_dto_block_date_none(self):
        """
        <summary>
        Отсутствие блокировки передаётся пустой строкой.
        </summary>
        """
        # Подготовка
        dto = settings_dto()

        # Действие
        dto.block_date = None

        # Проверка
        assert dto.block_date == ""

    def test_fail_settings_dto_from_dict_block_date_invalid_type(self):
        """
        <summary>
        Дата блокировки, переданная числом, отклоняется валидатором типа.
        </summary>
        """
        # Подготовка
        data = {"block_date": 20261105}

        # Действие и Проверка
        with pytest.raises(argument_exception):
            settings_dto().from_dict(data)
