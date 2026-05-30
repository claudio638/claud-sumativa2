"""
clientes/views.py
Todas las consultas usan el ORM (parametrized queries) → SQL injection imposible.
"""
import logging
from django.contrib import messages
from django.shortcuts import redirect, render
from .forms import ClienteForm, RegistrarForm
from .models import Cliente

logger = logging.getLogger("clientes.security")


def _get_ip(request) -> str:
    x_fwd = request.META.get("HTTP_X_FORWARDED_FOR")
    return x_fwd.split(",")[0].strip() if x_fwd else request.META.get("REMOTE_ADDR", "unknown")


def inicio(request):
    return render(request, "clientes/inicio.html")


def crear_cliente(request):
    if request.method == "POST":
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save(commit=False)
            cliente.visitas = 1
            cliente.save()
            messages.success(request, f"Cliente guardado exitosamente. (Registro nº {cliente.visitas} para {cliente.correo})")
            return redirect("crear_cliente")
        else:
            logger.info("Formulario inválido crear_cliente | IP: %s | errores: %s",
                        _get_ip(request), list(form.errors.keys()))
    else:
        form = ClienteForm()
    return render(request, "clientes/cliente_form.html", {"form": form})


def registrar(request):
    form = RegistrarForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        correo = form.cleaned_data["correo"]
        try:
            # ORM genera SELECT ... WHERE correo = $1 (parametrizado — no inyectable)
            cliente = Cliente.objects.get(correo=correo)
            cliente.visitas += 1
            cliente.save(update_fields=["visitas"])
            messages.success(request, f"Cliente guardado exitosamente. Este correo se ha registrado {cliente.visitas} veces.")
            return redirect("registrar")
        except Cliente.DoesNotExist:
            # Mensaje genérico: no revela si el correo existe
            form.add_error("correo", "No pudimos procesar el registro. Verifica el correo o usa 'Nuevo registro'.")
            logger.warning("Correo no encontrado | IP: %s | correo: %s", _get_ip(request), correo)
    return render(request, "clientes/registrar.html", {"form": form})
