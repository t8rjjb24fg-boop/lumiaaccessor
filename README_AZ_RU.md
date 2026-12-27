# LUMIA ACCESSORY

AZ: Flask əsaslı mağaza layihəsi. Müştərilər məhsullara baxır və Telegram vasitəsilə sifariş üçün əlaqə saxlayır. `/login` ünvanında admin panelinə daxil olmaq mümkündür.

RU: Магазин на Flask. Покупатели просматривают товары и связываются для заказа через Telegram. Панель администратора доступна по адресу `/login`.

## Local run / Локальный запуск
1. `pip install -r requirements.txt`
2. Set environment variables: `ADMIN_PASSWORD`, `SECRET_KEY`, `TELEGRAM_USERNAME`.
3. `python app.py`
4. Open `http://127.0.0.1:5000`

Default admin password for local testing only: `ChangeMe123!`. Change it before public launch.

## Important before real public launch
The included SQLite database and uploaded images are stored on the server filesystem. On free hosting, files may be erased during redeploy/restart. Configure persistent disk or managed database plus persistent/object image storage before accepting real orders. Do not use the default password. Payments are not integrated. Stock is adjusted manually in the admin panel after confirming an order.
