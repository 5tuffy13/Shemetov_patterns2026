from typing import Dict, Optional, Set, Tuple
from Src.Core.abstract_reference import abstract_reference


class reference_service:
    """
    Сервис контроля ссылочной целостности сущностей на базе индекса обратных зависимостей.
    Для каждой сущности хранит виды входящих связей, что позволяет выборочно
    игнорировать часть связей при проверке удаления.
    """

    COMPOSITION_KIND = "receipt_composition"
    NESTING_KIND = "receipt_nesting"
    TRANSACTION_KIND = "transaction"
    RECEIPT_ROW_RANGE_KIND = "receipt_row_range"
    RANGE_BASE_KIND = "range_base"
    NOMENCLATURE_ATTRIBUTE_KIND = "nomenclature_attribute"
    GENERIC_KIND = "generic"

    def __init__(self, storage=None):
        """
        Инициализация сервиса с построением хеш-индекса зависимостей O(1)
        """
        self.__storage = storage
        self.__dependency_index: Dict[str, Dict[str, Set[str]]] = {}
        if storage is not None:
            self.rebuild(storage)

    @property
    def dependency_index(self) -> Dict[str, Dict[str, Set[str]]]:
        """
        Индекс обратных ссылок (target_id -> вид связи -> множество описаний)
        """
        return self.__dependency_index

    def rebuild(self, storage) -> None:
        """
        Построение обратного индекса зависимостей за один проход O(N) через рефлексию
        """
        self.__storage = storage
        self.__dependency_index.clear()

        if storage is None:
            return

        for category_key in storage.keys():
            for entity in storage.get_all(category_key):
                self._index_entity_dependencies(entity)

    def _index_entity_dependencies(self, entity: abstract_reference) -> None:
        """
        Рефлексивное извлечение исходящих ссылок сущности и регистрация в обратном индексе
        """
        if not isinstance(entity, abstract_reference):
            return

        entity_name = getattr(entity, "name", entity.__class__.__name__)
        entity_type = entity.__class__.__name__

        for attr in dir(entity):
            if attr.startswith("_"):
                continue
            try:
                val = getattr(entity, attr)
            except Exception:
                continue

            # Прямая ссылка на другую доменную модель
            if isinstance(val, abstract_reference) and val.id != entity.id:
                self._register_dependency(val.id, attr, entity_name, entity_type)

            # Табличная часть или список ссылок
            elif isinstance(val, list):
                for item in val:
                    self._index_list_item(entity_name, entity.id, item)

    def _index_list_item(self, entity_name: str, entity_id: str, item) -> None:
        """
        Регистрация ссылок элемента табличной части с учетом типа самого элемента
        """
        item_type = item.__class__.__name__
        for sub_attr in dir(item):
            if sub_attr.startswith("_"):
                continue
            try:
                sub_val = getattr(item, sub_attr)
            except Exception:
                continue
            if isinstance(sub_val, abstract_reference) and sub_val.id != entity_id:
                self._register_dependency(sub_val.id, sub_attr, entity_name, item_type)

    def _resolve_dependency_kind(self, attr_name: str, owner_type: str) -> str:
        """
        Определение вида связи по имени атрибута и типу владеющей сущности
        """
        owner = owner_type.lower()

        if "transaction" in owner:
            return self.TRANSACTION_KIND

        if "receipt_row" in owner:
            if attr_name == "nomenclature":
                return self.COMPOSITION_KIND
            if attr_name == "receipt":
                return self.NESTING_KIND
            if attr_name == "range":
                return self.RECEIPT_ROW_RANGE_KIND

        if attr_name == "base_range":
            return self.RANGE_BASE_KIND
        if attr_name in ("group", "range"):
            return self.NOMENCLATURE_ATTRIBUTE_KIND
        return self.GENERIC_KIND

    def _format_description(self, kind: str, parent_name: str, parent_type: str) -> str:
        """
        Формирование человекочитаемого описания связи по ее виду и владельцу
        """
        if kind == self.RANGE_BASE_KIND:
            return f"используется как базовая для единицы измерения '{parent_name}'"
        if kind == self.COMPOSITION_KIND:
            return f"используется в рецепте '{parent_name}'"
        if kind == self.NESTING_KIND:
            return f"используется как полуфабрикат в рецепте '{parent_name}'"
        if kind == self.TRANSACTION_KIND:
            return f"используется в складской транзакции '{parent_name}'"
        if kind == self.RECEIPT_ROW_RANGE_KIND:
            return f"используется в строке рецепта '{parent_name}'"
        if kind == self.NOMENCLATURE_ATTRIBUTE_KIND:
            return f"используется в номенклатуре '{parent_name}'"
        return f"связан с {parent_type} '{parent_name}'"

    def _register_dependency(self, target_id: str, attr_name: str, parent_name: str, owner_type: str) -> None:
        """
        Определить вид связи, построить описание и добавить зависимость в индекс O(1)
        """
        kind = self._resolve_dependency_kind(attr_name, owner_type)
        description = self._format_description(kind, parent_name, owner_type)
        self._add_dependency(target_id, kind, description)

    def _add_dependency(self, target_id: str, kind: str, description: str) -> None:
        """
        Добавить зависимость указанного вида в индекс обратных ссылок O(1)
        """
        if not target_id:
            return
        bucket = self.__dependency_index.setdefault(target_id, {})
        bucket.setdefault(kind, set()).add(description)

    def can_delete(self, identifier: str, ignored_kinds: Optional[Set[str]] = None) -> Tuple[bool, str]:
        """
        Проверка ссылочной целостности за O(1) с возможностью игнорировать заданные виды связей
        """
        if not identifier:
            return False, "Не указан идентификатор сущности"

        target_id = identifier.id if isinstance(identifier, abstract_reference) else str(identifier)

        if self.__storage is not None:
            for cat in self.__storage.keys():
                found = self.__storage.get_by_id(cat, target_id) or self.__storage.get_by_name(cat, target_id)
                if found:
                    target_id = found.id
                    break

        ignored = ignored_kinds or set()
        dependents = self.__dependency_index.get(target_id) or {}

        descriptions = [
            description
            for kind, kind_descriptions in dependents.items()
            if kind not in ignored
            for description in kind_descriptions
        ]

        if descriptions:
            reason = "; ".join(sorted(descriptions))
            return False, f"Запрещено удалять сущность: {reason}"

        return True, ""
