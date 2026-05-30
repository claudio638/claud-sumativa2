from django import forms
from .models import Cliente
from .validators import validar_rut, normalizar_telefono_chile, sanitizar_texto


class ClienteForm(forms.ModelForm):
    class Meta:
        model  = Cliente
        fields = ["nombre", "correo", "telefono", "rut"]
        widgets = {
            "nombre":   forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: Juan Pérez", "maxlength": "150"}),
            "correo":   forms.EmailInput(attrs={"class": "form-control", "placeholder": "Ej: juan@correo.cl", "maxlength": "254"}),
            "telefono": forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: +56 9 8765 4321", "maxlength": "20"}),
            "rut":      forms.TextInput(attrs={"class": "form-control", "placeholder": "Ej: 12.345.678-5", "maxlength": "20"}),
        }

    def clean_nombre(self):
        return sanitizar_texto(self.cleaned_data.get("nombre", ""), campo="nombre", max_len=150)

    def clean_rut(self):
        return validar_rut(self.cleaned_data.get("rut", ""))

    def clean_telefono(self):
        return normalizar_telefono_chile(self.cleaned_data.get("telefono", ""))


class RegistrarForm(forms.Form):
    correo = forms.EmailField(
        label="Correo electrónico",
        max_length=254,
        widget=forms.EmailInput(attrs={
            "class": "form-control form-control-lg",
            "placeholder": "Ingresa tu correo",
            "autofocus": True,
            "maxlength": "254",
        }),
    )
