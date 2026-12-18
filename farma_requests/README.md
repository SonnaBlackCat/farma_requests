# Farma Inc. — Request Tracking Core (CASE FI-7458)

Запуск тестів: `pip install pytest && python -m pytest -q` (з цієї папки)

## Структура
- `naive/request_manager.py` — наївна версія (стан «до»)
- `refactored/` — композиція + ABC + поліморфні типи (стан «після»)
- `tests/test_behavior.py` — одні й ті самі тести поведінки для обох версій (до і після рефакторингу)
- `tests/test_refactored_design.py` — перевірка архітектурних вимог

## Виявлені антипатерни наївної версії
| Антипатерн | Де в `naive/` | Як усунуто |
|---|---|---|
| God Object | `RequestManager` валідує, рахує ціну, зберігає, сповіщає, логує | `RequestService` лише координує; сховище, сповіщення, аудит — окремі залежності (`ports.py`) |
| Copy-paste | три гілки `if/elif` у `create` з однаковою валідацією | спільні `_require` / `_check_quantity` у базовому класі `Request` |
| Magic numbers | `1/2/3`, `30/90/10`, `12.5`, `5`, `25`, `"NEW"` | іменовані константи класів (`MAX_QUANTITY`, `UNIT_PRICE`…), `Status` enum, реєстр кодів |
| Перевірка типу через `if code == 3` | `approve` | поліморфізм: `Request.approval_messages()` |

## Вимоги завдання
- Спільний контракт: `refactored/base.py` — `Request(ABC)` з `@abstractmethod`
- Залежності через конструктор: `RequestService(repository, notifier, audit)`
- Збереження поведінки: `test_behavior.py` проходить на обох версіях (44 тести з 2 × 22)
- Новий тип без зміни клієнтського коду: `test_new_type_added_without_changing_client_code` — додається лише клас із `@register_request_type(код)`
