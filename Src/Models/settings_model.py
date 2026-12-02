import datetime
from typing import Optional

from Src.Core.abstract_reference import abstract_reference
from Src.Core.validator import argument_exception, validator
from Src.Dtos.report_type_enum import report_type_enum
from Src.Models.organization_model import organization_model


class settings_model(abstract_reference):
    """
    Модель настроек приложения
    """

    def __init__(self, name: str = "Настройки"):
        super().__init__(name)
        self.__company: organization_model | None = None
        self.__boss_name: str = ""
        self.__account_name: str = ""
        self.__is_first_start: bool = True
        self.__response_format: report_type_enum = report_type_enum.TXT
        self.__block_date: Optional[datetime.date] = None

    @property
    def block_date(self) -> Optional[datetime.date]:
        """
        Дата блокировки: движения до этой даты считаются закрытым периодом
        """
        return self.__block_date

    @block_date.setter
    def block_date(self, value) -> None:
        """
        Сеттер даты блокировки: пустое значение снимает блокировку
        """
        if value is None:
            self.__block_date = None
            return

        if isinstance(value, str):
            clean_value = value.strip()
            if not clean_value:
                self.__block_date = None
                return
            try:
                self.__block_date = datetime.date.fromisoformat(clean_value)
            except ValueError:
                raise argument_exception("block_date", "Ожидается формат YYYY-MM-DD")
            return

        if isinstance(value, datetime.datetime):
            self.__block_date = value.date()
            return

        if isinstance(value, datetime.date):
            self.__block_date = value
            return

        validator.validate_type(value, datetime.date, field_name="block_date")
        self.__block_date = value

    @property
    def first_start(self) -> bool:
        """
        Флаг первого запуска системы
        """
        return self.__is_first_start

    @first_start.setter
    def first_start(self, value: bool) -> None:
        validator.validate_type(value, bool, field_name="first_start")
        self.__is_first_start = value

    @property
    def is_first_start(self) -> bool:
        """
        Алиас для флага первого запуска системы
        """
        return self.first_start

    @is_first_start.setter
    def is_first_start(self, value: bool) -> None:
        self.first_start = value

    @property
    def company(self) -> organization_model | None:
        """
        Карточка организации
        """
        return self.__company

    @company.setter
    def company(self, value: organization_model) -> None:
        validator.validate(value, organization_model, field_name="company")
        self.__company = value

    @property
    def organization(self) -> organization_model | None:
        """
        Алиас для карточки организации
        """
        return self.__company

    @organization.setter
    def organization(self, value: organization_model) -> None:
        self.company = value

    @property
    def boss_name(self) -> str:
        """
        Наименование директора
        """
        return self.__boss_name

    @boss_name.setter
    def boss_name(self, value: str) -> None:
        validator.validate(value, str, 255, field_name="boss_name")
        self.__boss_name = value.strip()

    @property
    def account_name(self) -> str:
        """
        Наименование главного бухгалтера
        """
        return self.__account_name

    @account_name.setter
    def account_name(self, value: str) -> None:
        validator.validate(value, str, 255, field_name="account_name")
        self.__account_name = value.strip()

    @property
    def response_format(self) -> report_type_enum:
        """
        Формат отчета по умолчанию
        """
        return self.__response_format

    @response_format.setter
    def response_format(self, value: report_type_enum | str) -> None:
        """
        Сеттер формата отчета по умолчанию
        """
        if isinstance(value, str):
            value = report_type_enum.from_string(value)
        validator.validate_type(value, report_type_enum, field_name="response_format")
        self.__response_format = value
