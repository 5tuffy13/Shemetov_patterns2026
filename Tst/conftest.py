import sys
from pathlib import Path

import pytest

repo_root = Path(__file__).resolve().parent.parent
if str(repo_root) not in sys.path:
    sys.path.insert(0, str(repo_root))

from Src.Logics.settings_manager import settings_manager
from Src.Logics.storage_manager import storage_manager


@pytest.fixture(autouse=True)
def reset_lock_state():
    """
    <summary>
    Изоляция даты блокировки и кэша остатков между тестами прогона.
    </summary>
    """
    settings_manager().settings.block_date = None
    storage_manager().clear_balances()
    yield
    settings_manager().settings.block_date = None
    storage_manager().clear_balances()
