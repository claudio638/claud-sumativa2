from django.db import models


class Cliente(models.Model):
    nombre   = models.CharField(max_length=150, verbose_name="Nombre completo")
    correo   = models.EmailField(unique=True, verbose_name="Correo electrónico")
    telefono = models.CharField(max_length=9, verbose_name="Teléfono",
                                help_text="9 dígitos nacionales")
    rut      = models.CharField(max_length=12, unique=True, verbose_name="RUT",
                                help_text="Ej: 12345678-5")
    visitas  = models.PositiveIntegerField(default=1, verbose_name="Nº de registros")

    class Meta:
        verbose_name        = "Cliente"
        verbose_name_plural = "Clientes"
        ordering            = ["nombre"]

    def __str__(self):
        return f"{self.nombre} ({self.rut})"
