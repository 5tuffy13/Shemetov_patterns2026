import datetime
from typing import Optional

from Src.Core.validator import validator
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.range_model import range_model
from Src.Models.storage_model import storage_model


class balance_model:
    """
    Остаток номенклатуры на складе в единице измерения на дату расчёта.
    Ключ остатка составной: номенклатура, склад, единица измерения и дата.
    """

    def __init__(self) -> None:
        """
        Инициализация незаполненного остатка
        """
        self.__nomenclature: Optional[nomenclature_model] = None
        self.__storage: Optional[storage_model] = None
        self.__range: Optional[range_model] = None
        self.__quantity: float = 0.0
        self.__period: Optional[datetime.datetime] = None

    @property
    def nomenclature(self) -> nomenclature_model:
        """
        Номенклатура остатка
        """
        return self.__nomenclature

    @nomenclature.setter
    def nomenclature(self, value: nomenclature_model) -> None:
        """
        Сеттер номенклатуры с валидацией типа
        """
        validator.validate(value, nomenclature_model, field_name="nomenclature")
        self.__nomenclature = value

    @property
    def storage(self) -> storage_model:
        """
        Склад остатка
        """
        return self.__storage

    @storage.setter
    def storage(self, value: storage_model) -> None:
        """
        Сеттер склада с валидацией типа
        """
        validator.validate(value, storage_model, field_name="storage")
        self.__storage = value

    @property
    def range(self) -> range_model:
        """
        Единица измерения остатка
        """
        return self.__range

    @range.setter
    def range(self, value: range_model) -> None:
        """
        Сеттер единицы измерения с валидацией типа
        """
        validator.validate(value, range_model, field_name="range")
        self.__range = value

    @property
    def quantity(self) -> float:
        """
        Количество номенклатуры на складе; отрицательное значение означает недостачу
        """
        return self.__quantity

    @quantity.setter
    def quantity(self, value: float) -> None:
        """
        Сеттер количества с приведением к вещественному числу
        """
        validator.validate_type(value, (int, float), field_name="quantity")
        self.__quantity = float(value)

    @property
    def period(self) -> datetime.datetime:
        """
        Момент, на который рассчитан остаток
        """
        return self.__period

    @period.setter
    def period(self, value: datetime.datetime) -> None:
        """
        Сеттер даты расчёта остатка
        """
        validator.validate_type(value, datetime.datetime, field_name="period")
        self.__period = value

    @staticmethod
    def create(
        nomenclature: nomenclature_model,
        storage: storage_model,
        range_item: range_model,
        quantity: float,
        period: datetime.datetime,
    ) -> "balance_model":
        """
        Фабричный метод создания остатка номенклатуры на складе
        """
        balance = balance_model()
        balance.nomenclature = nomenclature
        balance.storage = storage
        balance.range = range_item
        balance.quantity = quantity
        balance.period = period
        return balance
