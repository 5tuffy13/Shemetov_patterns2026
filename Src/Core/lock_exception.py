from Src.Core.exception import operation_exception


class lock_exception(operation_exception):
    """
    Исключение запрета операции над данными закрытого периода
    """

    def __init__(self, message: str = "") -> None:
        """
        Инициализация исключения блокировки операции
        """
        super().__init__(message)
