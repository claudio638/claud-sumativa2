from django.contrib import admin
from .models import Cliente

@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display   = ["nombre", "correo", "telefono", "rut", "visitas"]
    search_fields  = ["nombre", "correo", "rut"]
    readonly_fields = ["visitas"]
