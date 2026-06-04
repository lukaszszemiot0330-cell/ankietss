from django.urls import path

from . import views

urlpatterns = [
    path('', views.ListaAnkietView.as_view(), name='lista_ankiet'),
    path('tworz/', views.TworzAnkieteView.as_view(), name='tworz_ankiete'),
    path('ankieta/<int:pk>/', views.WypelnijAnkieteView.as_view(), name='wypelnij_ankiete'),
    path('ankieta/<int:pk>/odpowiedz/', views.ZapiszOdpowiedzView.as_view(), name='zapisz_odpowiedz'),
    path('ankieta/<int:pk>/statystyki/', views.StatystykiView.as_view(), name='statystyki'),
    path('ankieta/<int:pk>/usun/', views.UsunAnkieteView.as_view(), name='usun_ankiete'),
]
