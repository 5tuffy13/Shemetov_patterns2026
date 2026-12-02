from typing import Any

from Src.Core.abstract_storage_rule import abstract_storage_rule
from Src.Core.lock_exception import lock_exception
from Src.Logics.balance_service import balance_service


class balance_relation_rule(abstract_storage_rule):
    """
    Правило запрета удаления сущности, связанной с рассчитанными остатками
    """

    def check_delete(self, storage: Any, entity: Any) -> None:
        """
        Запретить удаление склада, номенклатуры или единицы измерения из остатков
        """
        if balance_service(storage).is_related(entity):
            raise lock_exception("Запрещено удалять сущность: она связана с рассчитанными остатками")
