# Що виправлено

## Реєстрація / акаунти
- accounts/signals.py — `instance.profile.save()` падав (RelatedObjectDoesNotExist), якщо в користувача немає профілю; тепер `get_or_create`.
- accounts/forms.py — перевірка унікальності email, `UsernameField`, коректний `Meta`.
- register.html / login.html — прибрано дубль помилок (form.as_p вже їх виводить).
- base.html — стилі для `.errorlist`/підказок (помилки валідації були майже непомітні) + вивід `messages`.
- settings.py — `LANGUAGE_CODE='uk'` (повідомлення валідації українською), `TIME_ZONE='Europe/Kyiv'`, `LOGIN_URL`.
- accounts/views.py — профіль більше не затирає gamer_tag / bio / платформу порожніми рядками.
- profile.html — телефон бралася з `user_profile.phone` (поля нема), `product.name` → `product.title`, реальний статус замовлення.

## Інше
- orders/views.py — адреса доставки взагалі не зберігалась; додано transaction.atomic, select_for_update, перевірку залишку до створення замовлення, редірект при порожньому кошику.
- cart/cart.py — `copy()` → `deepcopy()` (Decimal/Product/форми потрапляли в сесію), пропуск видалених товарів, безпечний `clear()`.
- shop/admin.py — `product__name` → `product__title` (пошук у відгуках падав з FieldError).
- shop/views.py — дублікати імпортів, `get_product_reviews_context` повертав то `True`, то кортеж; захист від open redirect у `review_helpful`.
- requirements.txt і README.md були в UTF-16 — `pip install -r` на них ламається; перекодовано в UTF-8.
- Видалено порожній `shop/templates/shop/base.py`.
