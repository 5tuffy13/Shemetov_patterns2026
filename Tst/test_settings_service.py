import datetime

import pytest

from Src.Core.validator import argument_exception
from Src.Logics.settings_manager import settings_manager
from Src.Logics.settings_service import settings_service
from Src.Logics.storage_manager import storage_manager


class test_settings_service:
    """
    Проверки сервиса настроек и пересчёта остатков при смене даты блокировки
    """

    @pytest.fixture(autouse=True)
    def setup_service(self):
        """
        Подготовка хранилища и сервиса настроек
        """
        self.storage = storage_manager()
        self.storage.clear()
        self.storage.first_start()
        self.settings = settings_manager()
        self.service = settings_service(self.settings, self.storage)

    def _find_balance(self, nomenclature_name: str):
        """
        Поиск остатка по наименованию номенклатуры в кэше хранилища
        """
        return next(
            (item for item in self.storage.balances if item.nomenclature.name == nomenclature_name),
            None,
        )

    def test_success_get_settings_settings_service(self):
        """
        <summary>
        Сервис отдаёт структуру передачи данных настроек с датой блокировки.
        </summary>
        """
        # Действие
        dto = self.service.get_settings()

        # Проверка
        assert dto.block_date == ""
        assert dto.name == "Настройки"

    def test_success_change_block_date_settings_service(self):
        """
        <summary>
        Смена даты блокировки обновляет модель настроек и пересчитывает остатки:
        по муке на 2026-11-05 остаётся 50000 грамм.
        </summary>
        """
        # Действие
        dto = self.service.change_block_date("2026-11-05")

        # Проверка
        assert self.settings.settings.block_date == datetime.date(2026, 11, 5)
        assert dto.block_date == "2026-11-05"
        assert self._find_balance("Мука пшеничная").quantity == 50000.0

    def test_success_change_block_date_settings_service_clear(self):
        """
        <summary>
        Снятие блокировки пересчитывает остатки на текущую дату: по муке 38000 грамм.
        </summary>
        """
        # Подготовка
        self.service.change_block_date("2026-11-05")

        # Действие
        dto = self.service.change_block_date(None)

        # Проверка
        assert self.settings.settings.block_date is None
        assert dto.block_date == ""
        assert self._find_balance("Мука пшеничная").quantity == 38000.0

    def test_fail_change_block_date_settings_service_invalid(self):
        """
        <summary>
        Дата в недопустимом формате отклоняется до изменения настроек.
        </summary>
        """
        # Действие и Проверка
        with pytest.raises(argument_exception):
            self.service.change_block_date("05.11.2026")
