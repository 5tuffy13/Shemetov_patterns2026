from abc import ABC
from typing import Any, Optional


class abstract_storage_rule(ABC):
    """
    Абстрактное правило допустимости операции над сущностью хранилища.
    Наследник переопределяет только те проверки, которые относятся к его предметной области.
    """

    def check_add(self, storage: Any, entity: Any) -> None:
        """
        Проверить допустимость добавления сущности в хранилище
        """

    def check_update(self, storage: Any, current: Any, updated: Optional[Any]) -> None:
        """
        Проверить допустимость изменения сущности хранилища
        """

    def check_delete(self, storage: Any, entity: Any) -> None:
        """
        Проверить допустимость удаления сущности из хранилища
        """
