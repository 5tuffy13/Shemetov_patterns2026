#!/usr/bin/env bash
# Демонстрация постпроцессора очистки состава рецептов при удалении номенклатуры.
#
# Запуск сервера:            uv run --with flask python main.py
# Запуск демонстрации:       bash Scripts/demo_receipt_cleanup.sh
# Переопределение адреса:    BASE_URL=http://localhost:8080 bash Scripts/demo_receipt_cleanup.sh
#
# Данные сеются при импорте приложения, поэтому повторный прогон скрипта
# без перезапуска сервера завершится ошибкой 404: удаленная номенклатура
# уже отсутствует в хранилище.

set -euo pipefail

BASE_URL="${BASE_URL:-http://localhost:8080}"

echo "== (a) Состав рецептов до удаления =="
curl -s -w "\nHTTP %{http_code}\n" "$BASE_URL/api/entities/receipt"
rows_before=$(curl -s "$BASE_URL/api/entities/receipt" | jq -r '.[] | select(.name == "Пицца Пепперони") | .rows | length')
echo "Строк в рецепте 'Пицца Пепперони' до удаления: ${rows_before}"

echo
echo "== (b) Поиск и удаление номенклатуры 'Сыр Моцарелла' =="
mozzarella_id=$(curl -s "$BASE_URL/api/entities/nomenclature" | jq -r '.[] | select(.name == "Сыр Моцарелла") | .id')
echo "id номенклатуры 'Сыр Моцарелла': ${mozzarella_id}"
curl -s -w "\nHTTP %{http_code}\n" -X DELETE "$BASE_URL/api/entities/nomenclature/${mozzarella_id}"

echo
echo "== (c) Состав рецептов после удаления =="
curl -s -w "\nHTTP %{http_code}\n" "$BASE_URL/api/entities/receipt"
rows_after=$(curl -s "$BASE_URL/api/entities/receipt" | jq -r '.[] | select(.name == "Пицца Пепперони") | .rows | length')
echo "Строк в рецепте 'Пицца Пепперони' после удаления: ${rows_after} (было ${rows_before})"

echo
echo "== (d) Контрольный отказ: удаление номенклатуры 'Мука пшеничная' =="
flour_id=$(curl -s "$BASE_URL/api/entities/nomenclature" | jq -r '.[] | select(.name == "Мука пшеничная") | .id')
echo "id номенклатуры 'Мука пшеничная': ${flour_id}"
curl -s -w "\nHTTP %{http_code}\n" -X DELETE "$BASE_URL/api/entities/nomenclature/${flour_id}"

echo
echo "== (e) Журнал событий подсистемы receipt_manager =="
curl -s -w "\nHTTP %{http_code}\n" "$BASE_URL/api/logs?subsystem=receipt_manager"

echo
echo "== (e) Экспорт журнала receipt_manager в формате TXT =="
curl -s -w "\nHTTP %{http_code}\n" "$BASE_URL/api/logs/export?format=TXT&subsystem=receipt_manager"
