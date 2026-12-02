import datetime

import pytest

from Src.Logics.settings_manager import settings_manager


class test_settings_deserialization:
    """
    Проверки загрузки даты блокировки из файла настроек
    """

    @pytest.fixture(autouse=True)
    def restore_defaults(self):
        """
        Возврат настроек по умолчанию после проверки отдельного файла
        """
        yield
        try:
            settings_manager().load()
        except Exception:
            pass

    def test_success_settings_manager_load_block_date(self, tmp_path):
        """
        <summary>
        Дата блокировки из JSON-файла настроек восстанавливается как календарная дата.
        </summary>
        """
        # Подготовка
        settings_file = tmp_path / "block_date_settings.json"
        settings_file.write_text(
            """{
                "company": {
                    "name": "Тестовая компания",
                    "inn": "1234567890",
                    "bik": "123456789",
                    "account": "12345678901",
                    "ownership_form": "ООО"
                },
                "block_date": "2026-11-05"
            }""",
            encoding="utf-8",
        )

        # Действие
        settings_manager().load(str(settings_file))

        # Проверка
        assert settings_manager().settings.block_date == datetime.date(2026, 11, 5)

    def test_success_settings_manager_load_without_block_date(self, tmp_path):
        """
        <summary>
        Файл настроек без даты блокировки оставляет блокировку снятой.
        </summary>
        """
        # Подготовка
        settings_file = tmp_path / "empty_block_date_settings.json"
        settings_file.write_text(
            """{
                "company": {
                    "name": "Тестовая компания",
                    "inn": "1234567890",
                    "bik": "123456789",
                    "account": "12345678901",
                    "ownership_form": "ООО"
                }
            }""",
            encoding="utf-8",
        )

        # Действие
        settings_manager().load(str(settings_file))

        # Проверка
        assert settings_manager().settings.block_date is None
