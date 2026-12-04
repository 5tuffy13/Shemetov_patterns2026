from typing import Any, Dict, Optional
from Src.Core.abstract_observer import abstract_observer
from Src.Core.event_type_enum import event_type_enum
from Src.Core.log_level_enum import log_level_enum
from Src.Core.validator import validator
from Src.Logics.observer import observer
from Src.Logics.storage_manager import storage_manager
from Src.Models.nomenclature_model import nomenclature_model
from Src.Models.receipt_model import receipt_model


class receipt_composition_observer(abstract_observer):
    """
    Наблюдатель-постпроцессор, очищающий состав технологических карт
    при удалении номенклатуры и журналирующий результат очистки
    """

    def __init__(self, storage: Optional[storage_manager] = None):
        """
        Инициализация наблюдателя и подписка на глобальную шину событий
        """
        if storage is not None:
            validator.validate_type(storage, storage_manager, field_name="storage")
        self.__storage = storage
        observer().add(self)

    @property
    def storage(self) -> Optional[storage_manager]:
        """
        Хранилище, состав рецептов которого подлежит очистке
        """
        return self.__storage

    def handle(self, event: event_type_enum, params: Optional[Dict[str, Any]] = None) -> None:
        """
        Обработка события удаления номенклатуры и запуск очистки рецептов
        """
        validator.validate_type(event, event_type_enum, field_name="event")
        if params is not None:
            validator.validate_type(params, dict, field_name="params")

        data = params or {}
        if event != event_type_enum.ENTITY_DELETION_REQUESTED:
            return
        if data.get("category_key") != storage_manager.nomenclature_key():
            return
        if self.__storage is None:
            return

        entity_id = data.get("entity_id")
        if not entity_id:
            return

        nomenclature = self.__storage.get_by_id(storage_manager.nomenclature_key(), entity_id)
        if not isinstance(nomenclature, nomenclature_model):
            return

        self.remove_from_receipts(nomenclature)

    def remove_from_receipts(self, nomenclature: nomenclature_model) -> int:
        """
        Удалить номенклатуру из всех рецептов хранилища и вернуть число удаленных строк
        """
        validator.validate_type(nomenclature, nomenclature_model, field_name="nomenclature")
        if self.__storage is None:
            return 0

        total_removed = 0
        for receipt in self.__storage.receipts:
            removed = receipt.remove_rows_by_nomenclature(nomenclature)
            if removed > 0:
                total_removed += removed
                self._notify_cleaned(receipt, nomenclature.name, removed)

        return total_removed

    def _notify_cleaned(self, receipt: receipt_model, nomenclature_name: str, removed: int) -> None:
        """
        Опубликовать событие очистки состава конкретного рецепта
        """
        message = (
            f"Из состава рецепта '{receipt.name}' удалена номенклатура "
            f"'{nomenclature_name}': строк={removed}"
        )
        if len(receipt.rows) == 0:
            message += "; рецепт остался без состава"

        observer().notify(
            event_type_enum.RECEIPT_COMPOSITION_CLEANED,
            {
                "subsystem": "receipt_manager",
                "level": log_level_enum.INFO,
                "message": message,
            },
        )
