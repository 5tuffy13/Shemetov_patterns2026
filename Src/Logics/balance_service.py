import datetime
from typing import Dict, List, Optional, Tuple

from Src.Core.abstract_reference import abstract_reference
from Src.Core.event_type_enum import event_type_enum
from Src.Core.log_level_enum import log_level_enum
from Src.Core.validator import argument_exception
from Src.Logics.observer import observer
from Src.Logics.settings_manager import settings_manager
from Src.Models.balance_model import balance_model


class balance_service:
    """
    Сервис расчёта остатков номенклатуры на складах на выбранную дату
    """

    def __init__(self, storage, settings: Optional[settings_manager] = None):
        """
        Инициализация сервиса расчёта остатков
        """
        self.__storage = storage
        self.__settings = settings if settings is not None else settings_manager()

    @property
    def storage(self):
        """
        Хранилище доменных моделей с движениями номенклатуры
        """
        return self.__storage

    @property
    def settings(self) -> settings_manager:
        """
        Менеджер настроек с датой блокировки
        """
        return self.__settings

    def calculate(self, as_of=None) -> List[balance_model]:
        """
        Рассчитать остатки на дату и сохранить результат в кэше хранилища
        """
        try:
            target_date = self._resolve_date(as_of)
            period = datetime.datetime.combine(target_date, datetime.time.min)

            groups: Dict[Tuple[str, str, str], Dict] = {}
            for transaction in self.storage.transactions:
                if transaction.storage is None or transaction.nomenclature is None or transaction.range is None:
                    observer().notify(
                        event_type_enum.BALANCE_ERROR,
                        {
                            "subsystem": "warehouse",
                            "level": log_level_enum.ERROR,
                            "message": f"Транзакция id={transaction.id} пропущена: не указаны склад, номенклатура или единица измерения",
                        },
                    )
                    continue

                if transaction.period.date() > target_date:
                    continue

                key = (transaction.nomenclature.id, transaction.storage.id, transaction.range.id)
                if key not in groups:
                    groups[key] = {
                        "nomenclature": transaction.nomenclature,
                        "storage": transaction.storage,
                        "range": transaction.range,
                        "quantity": 0.0,
                    }
                groups[key]["quantity"] += float(transaction.value)

            result: List[balance_model] = []
            for group in groups.values():
                result.append(
                    balance_model.create(
                        group["nomenclature"],
                        group["storage"],
                        group["range"],
                        group["quantity"],
                        period,
                    )
                )

            self.storage.replace_balances(result)
            observer().notify(
                event_type_enum.BALANCE_CALCULATED,
                {
                    "subsystem": "warehouse",
                    "level": log_level_enum.INFO,
                    "message": f"Рассчитаны остатки на {target_date.isoformat()}: позиций={len(result)}",
                },
            )
            return result
        except Exception as ex:
            observer().notify(
                event_type_enum.BALANCE_ERROR,
                {
                    "subsystem": "warehouse",
                    "level": log_level_enum.ERROR,
                    "message": f"Ошибка расчёта остатков: {ex}",
                },
            )
            raise

    def is_related(self, entity: abstract_reference) -> bool:
        """
        Проверить, участвует ли сущность в рассчитанных остатках
        """
        if self.storage is None or entity is None:
            return False

        entity_id = getattr(entity, "id", "")
        if not entity_id:
            return False

        for balance in self.storage.balances:
            if entity_id in (balance.nomenclature.id, balance.storage.id, balance.range.id):
                return True
        return False

    def _resolve_date(self, as_of=None) -> datetime.date:
        """
        Определить дату расчёта: переданная дата, затем дата блокировки, затем текущая дата
        """
        parsed = self._to_date(as_of)
        if parsed is not None:
            return parsed

        block_date = self.settings.settings.block_date
        if block_date is not None:
            return block_date

        return datetime.date.today()

    def _to_date(self, value) -> Optional[datetime.date]:
        """
        Привести значение к календарной дате; пустое значение означает «взять из настроек»
        """
        if value is None:
            return None

        if isinstance(value, datetime.datetime):
            return value.date()

        if isinstance(value, datetime.date):
            return value

        if isinstance(value, str):
            clean_value = value.strip()
            if not clean_value:
                return None
            try:
                return datetime.date.fromisoformat(clean_value)
            except ValueError:
                raise argument_exception("as_of", "Ожидается дата в формате YYYY-MM-DD")

        raise argument_exception("as_of", "Ожидается дата в формате YYYY-MM-DD")
