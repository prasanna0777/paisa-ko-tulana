# converter/urls.py

from django.urls import path
from converter import views

urlpatterns = [
    path('', views.home_view, name='home'),
]
