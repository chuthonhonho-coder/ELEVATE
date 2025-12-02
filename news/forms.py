from django import forms
from django.core.exceptions import ValidationError
from .models import CustomUser, Category, Article, Comment, Report, ArticleImage
import hashlib
#FORM THÊM USER TRONG TRANG QUẢN TRỊ
# news/forms.py
class AddUserForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, required=True)

    class Meta:
        model = CustomUser
        fields = ['username', 'email', 'password', 'role', 'status', 'avatar']
        username = forms.CharField(max_length=100, label="Tên người dùng")

        def clean_username(self):
            username = self.cleaned_data.get('username', '').strip()
            if len(username) > 30:
                raise forms.ValidationError("Tên người dùng không được vượt quá 30 ký tự")
            return username

    def save(self, commit=True):
        user = super().save(commit=False)
        raw_password = self.cleaned_data['password']
        user.set_password(raw_password)  # dùng set_password để hash chuẩn Django
        if commit:
            user.save()
        return user

# ------------------ USER CREATION FORM TỰ BUILD ------------------
import hashlib
from django import forms
from .models import CustomUser

class CustomUserCreationForm(forms.ModelForm):
    password1 = forms.CharField(
        label="Mật khẩu",
        widget=forms.PasswordInput(attrs={"placeholder": "Mật khẩu"})
    )
    password2 = forms.CharField(
        label="Nhập lại mật khẩu",
        widget=forms.PasswordInput(attrs={"placeholder": "Nhập lại mật khẩu"})
    )

    class Meta:
        model = CustomUser
        fields = ("username", "email")
        widgets = {
            "username": forms.TextInput(attrs={"placeholder": "Tên đăng nhập"}),
            "email": forms.EmailInput(attrs={"placeholder": "Email"}),
        }


    def clean(self):
        cleaned_data = super().clean()
        p1 = cleaned_data.get("password1")
        p2 = cleaned_data.get("password2")

        if not p1 or not p2:
            self.add_error("password1", "Mật khẩu không được để trống")
        elif p1 != p2:
            self.add_error("password2", "Mật khẩu không trùng khớp")
        elif len(p1) < 6:
            self.add_error("password1", "Mật khẩu phải ít nhất 6 ký tự")
        return cleaned_data

    def save(self, commit=True):
        user = super().save(commit=False)
        # Hash mật khẩu bằng SHA256
        raw_password = self.cleaned_data["password1"]
        user.password = hashlib.sha256(raw_password.encode("utf-8")).hexdigest()
        user.role = "user"  # role mặc định
        if commit:
            user.save()
        return user

# ------------------ USER CHANGE FORM ------------------
class CustomUserChangeForm(forms.ModelForm):
    class Meta:
        model = CustomUser
        fields = ("username", "email")

# ------------------ AUTH FORM ------------------
class CustomAuthForm(forms.Form):  # Thay vì kế thừa AuthenticationForm
    username = forms.CharField(widget=forms.TextInput(attrs={"placeholder": "Tên đăng nhập"}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={"placeholder": "Mật khẩu"}))

    def clean(self):
        cleaned_data = super().clean()
        # Bạn có thể thêm logic check username/password với CustomUser ở đây
        return cleaned_data

# Các form khác giữ nguyên...

# ------------------ Category Form ------------------
class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ["name"]
        widgets = {
            "name": forms.TextInput(attrs={"class": "form-control"})
        }

# ------------------ Article Form ------------------
class ArticleForm(forms.ModelForm):
    class Meta:
        model = Article
        fields = ["title", "content", "category", "note"]
        widgets = {"note": forms.Textarea(attrs={"rows": 3})}

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)  # pop user khỏi kwargs trước khi gọi super()
        super().__init__(*args, **kwargs)
#NOTEFORM
from django import forms
from .models import Note

class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['title', 'content']


# ------------------ Article Image Form ------------------
class ArticleImageForm(forms.ModelForm):
    class Meta:
        model = ArticleImage
        fields = ["article", "image", "is_thumbnail", "display_order"]

# ------------------ Comment Form ------------------
class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ["article", "content", "parent"]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user:
            instance.user = self.user
        if commit:
            instance.save()
        return instance

# ------------------ Report Form ------------------
class ReportForm(forms.ModelForm):
    class Meta:
        model = Report
        fields = ["comment", "reason"]

    def __init__(self, *args, **kwargs):
        self.user = kwargs.pop("user", None)
        super().__init__(*args, **kwargs)

    def save(self, commit=True):
        instance = super().save(commit=False)
        if self.user:
            instance.user = self.user
        if commit:
            instance.save()
        return instance
