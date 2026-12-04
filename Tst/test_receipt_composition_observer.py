import pytest
from Src.Core.event_type_enum import event_type_enum
from Src.Core.exception import argument_exception
from Src.Core.log_level_enum import log_level_enum
from Src.Logics.log_service import log_service
from Src.Logics.observer import observer
from Src.Logics.receipt_composition_observer import receipt_composition_observer
from Src.Logics.storage_manager import storage_manager


class test_receipt_composition_observer:
    """
    Модульные тесты наблюдателя-постпроцессора очистки состава рецептов
    """

    @pytest.fixture(autouse=True)
    def setup_observer(self):
        # Подготовка
        self.storage = storage_manager()
        self.storage.clear()
        self.storage.first_start()
        self.cleaner = receipt_composition_observer(self.storage)
        yield
        # Очистка глобальной шины и хранилища между тестами
        observer().delete(self.cleaner)
        self.storage.clear()

    def test_success_observer_removes_nomenclature_from_receipt(self):
        """
        <summary>
        Проверка удаления номенклатуры из состава рецепта наблюдателем
        </summary>
        """
        # Подготовка
        mozzarella = self.storage.get_nomenclature("Сыр Моцарелла")
        pizza = self.storage.get_receipt("Пицца Пепперони")
        assert mozzarella is not None
        assert pizza is not None
        assert len(pizza.rows) == 4

        # Действие
        removed = self.cleaner.remove_from_receipts(mozzarella)

        # Проверка
        assert removed == 1
        assert len(pizza.rows) == 3
        assert all(row.nomenclature != mozzarella for row in pizza.rows)

    def test_success_observer_skips_non_nomenclature_category(self):
        """
        <summary>
        Проверка игнорирования события удаления сущности не из категории номенклатуры
        </summary>
        """
        # Подготовка
        pizza = self.storage.get_receipt("Пицца Пепперони")
        warehouse = self.storage.storages[0]
        assert pizza is not None
        assert len(pizza.rows) == 4

        # Действие
        self.cleaner.handle(
            event_type_enum.ENTITY_DELETION_REQUESTED,
            {
                "category_key": storage_manager.storage_key(),
                "entity_id": warehouse.id,
                "entity_name": warehouse.name,
            },
        )

        # Проверка
        assert len(pizza.rows) == 4

    def test_success_observer_returns_zero_when_nomenclature_absent(self):
        """
        <summary>
        Проверка возврата нуля, когда номенклатура не входит ни в один рецепт
        </summary>
        """
        # Подготовка
        waffle = self.storage.get_nomenclature("Вафли хрустящие")
        assert waffle is not None

        # Действие
        removed = self.cleaner.remove_from_receipts(waffle)

        # Проверка
        assert removed == 0

    def test_success_observer_logs_cleanup_event(self):
        """
        <summary>
        Проверка публикации события RECEIPT_COMPOSITION_CLEANED с корректной записью журнала
        </summary>
        """
        # Подготовка
        log_svc = log_service()
        log_svc.ensure_subscribed()
        log_svc.clear()
        mozzarella = self.storage.get_nomenclature("Сыр Моцарелла")
        assert mozzarella is not None

        try:
            # Действие
            self.cleaner.remove_from_receipts(mozzarella)

            # Проверка
            entries = log_svc.get_all()
            cleaned = [e for e in entries if e.event_type == event_type_enum.RECEIPT_COMPOSITION_CLEANED]
            assert len(cleaned) == 1
            assert cleaned[0].subsystem == "receipt_manager"
            assert cleaned[0].level == log_level_enum.INFO
            assert "Пицца Пепперони" in cleaned[0].message
            assert "Сыр Моцарелла" in cleaned[0].message
            assert "строк=1" in cleaned[0].message
        finally:
            log_svc.clear()

    def test_fail_observer_invalid_storage_type(self):
        """
        <summary>
        Проверка выброса исключения при передаче в конструктор наблюдателя невалидного хранилища
        </summary>
        """
        # Действие и проверка
        with pytest.raises(argument_exception):
            receipt_composition_observer("не хранилище")
