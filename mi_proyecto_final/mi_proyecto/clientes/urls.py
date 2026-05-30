from django.urls import path
from . import views

urlpatterns = [
    path("",        views.inicio,        name="inicio"),
    path("nuevo/",  views.crear_cliente, name="crear_cliente"),
    path("entrar/", views.registrar,     name="registrar"),
]
