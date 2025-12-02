import django
import hashlib
import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "news_site.settings")
django.setup()

from news.models import CustomUser   # đổi app thành tên app thật của bạn

username = "admin2"
email = "admin@example.com"
raw_password = "admin123"

hashed = hashlib.sha256(raw_password.encode("utf-8")).hexdigest()

if not CustomUser.objects.filter(username=username).exists():
    CustomUser.objects.create(
        username=username,
        email=email,
        password=hashed,
        role="admin",
    )
    print("✔ Admin created successfully!")
else:
    print("⚠ Admin already exists.")
