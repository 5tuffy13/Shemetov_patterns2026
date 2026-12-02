from typing import TYPE_CHECKING, Any, Optional

from Src.Core.event_type_enum import event_type_enum
from Src.Core.log_level_enum import log_level_enum
from Src.Dtos.settings_dto import settings_dto
from Src.Logics.balance_service import balance_service
from Src.Logics.observer import observer
from Src.Logics.settings_manager import settings_manager

if TYPE_CHECKING:
    from Src.Logics.storage_manager import storage_manager


class settings_service:
    """
    Сервис настроек приложения: чтение параметров и смена даты блокировки
    """

    def __init__(self, settings: settings_manager, storage: Optional["storage_manager"] = None):
        """
        Инициализация сервиса настроек с доступом к хранилищу остатков
        """
        self.__settings = settings
        self.__storage = storage

    @property
    def settings(self) -> settings_manager:
        """
        Менеджер настроек приложения
        """
        return self.__settings

    @property
    def storage(self) -> Optional["storage_manager"]:
        """
        Хранилище доменных моделей для пересчёта остатков
        """
        return self.__storage

    def get_settings(self) -> settings_dto:
        """
        Получить текущие настройки в виде структуры передачи данных
        """
        return settings_dto().from_domain_model(self.settings.settings)

    def change_block_date(self, value: Any) -> settings_dto:
        """
        Установить дату блокировки, пересчитать остатки и вернуть настройки
        """
        self.settings.settings.block_date = value

        if self.storage is not None:
            balance_service(self.storage, self.settings).calculate(self.settings.settings.block_date)

        block_date = self.settings.settings.block_date
        observer().notify(
            event_type_enum.CHANGE_SETTINGS,
            {
                "subsystem": "settings_manager",
                "level": log_level_enum.INFO,
                "message": (
                    f"Дата блокировки установлена: {block_date.isoformat()}"
                    if block_date is not None
                    else "Дата блокировки снята"
                ),
            },
        )
        return self.get_settings()
