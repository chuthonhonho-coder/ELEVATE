# news/context_processors.py

from .models import CustomUser

def session_user(request):
    """Đưa user từ session vào template context"""
    user_id = request.session.get("user_id")
    user = None
    if user_id:
        try:
            user = CustomUser.objects.get(id=user_id)
        except CustomUser.DoesNotExist:
            pass
    return {'session_user': user}
