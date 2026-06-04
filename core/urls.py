from django.contrib import admin
from django.urls import include, path

urlpatterns = [
    path('admin/', admin.site.urls),
    path('konto/', include('users.urls')),
    path('api/', include('api.urls')),
    path('', include('ankiety.urls')),
]
