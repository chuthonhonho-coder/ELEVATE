import shutil
import os

# Thư mục chứa template gốc (sports-master)
SOURCE_DIR = r"C:\Users\Acer\Downloads\HỌC Kì 1 NĂM 2025 - 2026\Lập trình web\sports-master\sports-master"

# Thư mục static của app news
DEST_DIR = r"C:\Downloads\Dự án nhóm\Basketball\news_site\news\static\news"

# Các thư mục cần copy
folders = ["css", "js", "images", "fonts"]

for folder in folders:
    src = os.path.join(SOURCE_DIR, folder)
    dest = os.path.join(DEST_DIR, folder)
    if os.path.exists(src):
        print(f"📁 Đang copy {src} -> {dest}")
        shutil.copytree(src, dest, dirs_exist_ok=True)

print("✅ Hoàn tất copy lại toàn bộ CSS/JS/Images/Fonts")
