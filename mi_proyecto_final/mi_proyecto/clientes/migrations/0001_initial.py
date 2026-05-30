from django.db import migrations, models

class Migration(migrations.Migration):
    initial = True
    dependencies = []
    operations = [
        migrations.CreateModel(
            name="Cliente",
            fields=[
                ("id",       models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("nombre",   models.CharField(max_length=150, verbose_name="Nombre completo")),
                ("correo",   models.EmailField(max_length=254, unique=True, verbose_name="Correo electrónico")),
                ("telefono", models.CharField(max_length=9, verbose_name="Teléfono", help_text="9 dígitos nacionales")),
                ("rut",      models.CharField(max_length=12, unique=True, verbose_name="RUT", help_text="Ej: 12345678-5")),
                ("visitas",  models.PositiveIntegerField(default=1, verbose_name="Nº de registros")),
            ],
            options={"verbose_name": "Cliente", "verbose_name_plural": "Clientes", "ordering": ["nombre"]},
        ),
    ]
