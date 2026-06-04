from django.contrib.auth import views as auth_views
from django.urls import path

from .forms import LogowanieForm
from .views import RejestracjaView

urlpatterns = [
    path('rejestracja/', RejestracjaView.as_view(), name='rejestracja'),
    path('logowanie/', auth_views.LoginView.as_view(
        template_name='registration/logowanie.html',
        authentication_form=LogowanieForm), name='login'),
    path('wyloguj/', auth_views.LogoutView.as_view(), name='logout'),
    path('zmien-haslo/', auth_views.PasswordChangeView.as_view(
        template_name='registration/zmien_haslo.html',
        success_url='/konto/zmien-haslo/gotowe/'), name='password_change'),
    path('zmien-haslo/gotowe/', auth_views.PasswordChangeDoneView.as_view(
        template_name='registration/zmien_haslo_gotowe.html'), name='password_change_done'),
]
