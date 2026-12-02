from typing import Any, Optional

from Src.Core.abstract_storage_rule import abstract_storage_rule
from Src.Core.lock_exception import lock_exception
from Src.Logics.settings_manager import settings_manager


class transaction_lock_rule(abstract_storage_rule):
    """
    Правило запрета проведения, изменения и удаления транзакций закрытого периода
    """

    def __init__(self, settings: settings_manager):
        """
        Инициализация правила с менеджером настроек
        """
        self.__settings = settings

    @property
    def settings(self) -> settings_manager:
        """
        Менеджер настроек с датой блокировки
        """
        return self.__settings

    def check_add(self, storage: Any, entity: Any) -> None:
        """
        Запретить проведение транзакции в закрытый период
        """
        self._check_period(entity)

    def check_update(self, storage: Any, current: Any, updated: Optional[Any]) -> None:
        """
        Запретить изменение транзакции закрытого периода и перенос в закрытый период
        """
        self._check_period(current)
        if updated is not None:
            self._check_period(updated)

    def check_delete(self, storage: Any, entity: Any) -> None:
        """
        Запретить удаление транзакции закрытого периода
        """
        self._check_period(entity)

    def _check_period(self, entity: Any) -> None:
        """
        Сравнить дату транзакции с датой блокировки
        """
        block_date = self.settings.settings.block_date
        if block_date is None or entity is None:
            return

        period = getattr(entity, "period", None)
        if period is None:
            return

        if period.date() < block_date:
            raise lock_exception(
                f"Операция запрещена: транзакция от {period.date().isoformat()} "
                f"попадает в закрытый период (дата блокировки {block_date.isoformat()})"
            )
