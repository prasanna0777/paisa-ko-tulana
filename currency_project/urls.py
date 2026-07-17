# currency_project/urls.py

from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('converter.urls')),
    path('', include('accounts.urls')), # register, login, logout at root
    path('api/', include('api.urls')),
]
