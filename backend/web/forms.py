from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth import get_user_model

User = get_user_model()


class CustomUserCreationForm(UserCreationForm):
    first_name = forms.CharField(
        label="Adınız",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Adınızı girin'})
    )
    last_name = forms.CharField(
        label="Soyadınız",
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Soyadınızı girin'})
    )
    email = forms.EmailField(
        label="E-posta",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'E-posta adresinizi girin'})
    )
    password1 = forms.CharField(
        label="Şifre",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Şifrenizi girin'})
    )
    password2 = forms.CharField(
        label="Şifre (Tekrar)",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Şifrenizi tekrar girin'})
    )
    role = forms.ChoiceField(
        choices=User.ROLE_CHOICES,
        widget=forms.RadioSelect,
        label="Kullanıcı Türü"
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email', 'password1', 'password2', 'role']

    def save(self, commit=True):
        user = super().save(commit=False)

        # Kullanıcı adını first_name'den türet (örnek: "dilara")
        base_username = self.cleaned_data['first_name'].lower()
        username = base_username
        counter = 1

        # Aynı username varsa sonuna numara ekle (örnek: dilara1, dilara2, ...)
        while User.objects.filter(username=username).exists():
            username = f"{base_username}{counter}"
            counter += 1

        user.username = username
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']

        if commit:
            user.save()
        return user


class CustomLoginForm(forms.Form):
    email = forms.EmailField(
        label="E-posta",
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'E-posta adresinizi girin'})
    )
    password = forms.CharField(
        label="Şifre",
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Şifrenizi girin'})
    )
