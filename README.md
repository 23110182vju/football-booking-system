Football Pitch Project

Hướng dẫn nhanh — Clone & chạy dự án

Yêu cầu
- Python 3.x
- pip

Các bước

1. Clone repository
```
git clone <REPO_URL>
cd <repo-folder>
```

2. Tạo virtual environment và kích hoạt
```
python3 -m venv .venv
source .venv/bin/activate
```

3. Cài dependencies
```
pip install -r requirements.txt
```

4. Áp migrations
```
python manage.py migrate
```

5. (Tùy chọn) Tạo superuser
```
python manage.py createsuperuser
```

6. Chạy server
```
python manage.py runserver
```

Ghi chú
- Thay `<REPO_URL>` bằng đường dẫn Git repository thực tế.
- Nếu repository đã kèm `db.sqlite3` và bạn muốn dùng database đó, có thể bỏ qua bước migrate.
- Để thoát virtualenv: `deactivate`.
