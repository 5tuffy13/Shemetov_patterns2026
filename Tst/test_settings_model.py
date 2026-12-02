import datetime

import pytest

from Src.Core.validator import argument_exception
from Src.Models.settings_model import settings_model


class test_settings_model:
    """
    Проверки параметра настроек «Дата блокировки»
    """

    def test_success_block_date_settings_model_iso_string(self):
        """
        <summary>
        Дата блокировки в формате ISO сохраняется как календарная дата.
        </summary>
        """
        # Подготовка
        model = settings_model()

        # Действие
        model.block_date = "2026-11-05"

        # Проверка
        assert model.block_date == datetime.date(2026, 11, 5)

    def test_success_block_date_settings_model_none_on_empty_string(self):
        """
        <summary>
        Пустая строка снимает блокировку: дата блокировки не установлена.
        </summary>
        """
        # Подготовка
        model = settings_model()
        model.block_date = "2026-11-05"

        # Действие
        model.block_date = ""

        # Проверка
        assert model.block_date is None

    def test_success_block_date_settings_model_from_datetime(self):
        """
        <summary>
        Момент времени приводится к своей календарной дате.
        </summary>
        """
        # Подготовка
        model = settings_model()

        # Действие
        model.block_date = datetime.datetime(2026, 11, 5, 18, 30, 0)

        # Проверка
        assert model.block_date == datetime.date(2026, 11, 5)

    def test_fail_block_date_settings_model_invalid_format(self):
        """
        <summary>
        Дата в формате «05.11.2026» не соответствует ISO и отклоняется.
        </summary>
        """
        # Подготовка
        model = settings_model()

        # Действие и Проверка
        with pytest.raises(argument_exception):
            model.block_date = "05.11.2026"

    def test_fail_block_date_settings_model_invalid_type(self):
        """
        <summary>
        Целое число вместо даты отклоняется валидатором типа.
        </summary>
        """
        # Подготовка
        model = settings_model()

        # Действие и Проверка
        with pytest.raises(argument_exception):
            model.block_date = 20261105

    def test_success_block_date_settings_model_default(self):
        """
        <summary>
        По умолчанию блокировка не установлена.
        </summary>
        """
        # Действие
        model = settings_model()

        # Проверка
        assert model.block_date is None
