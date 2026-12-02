from typing import Any, Dict

from Src.Core.abstract_dto import abstract_dto
from Src.Core.validator import validator
from Src.Models.balance_model import balance_model


class balance_dto(abstract_dto):
    """
    Плоское представление остатка номенклатуры для передачи через REST API
    """

    def __init__(
        self,
        storage_id: str = "",
        storage_name: str = "",
        nomenclature_id: str = "",
        nomenclature_name: str = "",
        range_name: str = "",
        quantity: float = 0.0,
        period: str = "",
    ):
        """
        Инициализация структуры передачи данных остатка
        """
        super().__init__()
        self.storage_id: str = str(storage_id).strip()
        self.storage_name: str = str(storage_name).strip()
        self.nomenclature_id: str = str(nomenclature_id).strip()
        self.nomenclature_name: str = str(nomenclature_name).strip()
        self.range_name: str = str(range_name).strip()
        self.quantity: float = float(quantity)
        self.period: str = str(period).strip()

    def from_domain_model(self, source: Any) -> "balance_dto":
        """
        Заполнить структуру передачи данных из доменного остатка
        """
        validator.validate_type(source, balance_model, field_name="source")

        self.storage_id = source.storage.id
        self.storage_name = source.storage.name
        self.nomenclature_id = source.nomenclature.id
        self.nomenclature_name = source.nomenclature.name
        self.range_name = source.range.name
        self.quantity = source.quantity
        self.period = source.period.isoformat()
        return self

    def from_dict(self, data: Dict[str, Any]) -> "balance_dto":
        """
        Заполнить структуру передачи данных из плоского словаря
        """
        validator.validate_type(data, dict, field_name="data")

        self.storage_id = str(data.get("storage_id", ""))
        self.storage_name = str(data.get("storage_name", ""))
        self.nomenclature_id = str(data.get("nomenclature_id", ""))
        self.nomenclature_name = str(data.get("nomenclature_name", ""))
        self.range_name = str(data.get("range_name", ""))
        self.quantity = float(data.get("quantity", 0.0))
        self.period = str(data.get("period", ""))
        return self

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразование остатка в плоский словарь для сериализации
        """
        return {
            "storage_id": self.storage_id,
            "storage_name": self.storage_name,
            "nomenclature_id": self.nomenclature_id,
            "nomenclature_name": self.nomenclature_name,
            "range_name": self.range_name,
            "quantity": round(self.quantity, 3),
            "period": self.period,
        }
