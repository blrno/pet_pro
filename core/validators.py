import re
from django.core.exceptions import ValidationError
from django.utils.translation import gettext as _

class CustomPasswordValidator:
    def validate(self, password, user=None):
        if len(password) < 8:
            raise ValidationError(_("A senha deve ter pelo menos 8 caracteres."))
        if not re.search(r'[A-Z]', password):
            raise ValidationError(_("A senha deve conter pelo menos uma letra maiúscula."))
        if not re.search(r'[a-z]', password):
            raise ValidationError(_("A senha deve conter pelo menos uma letra minúscula."))
        if not re.search(r'\d', password):
            raise ValidationError(_("A senha deve conter pelo menos um número."))
        # Aceita APENAS os caracteres especiais mostrados na tela: ! @ # $ % & *
        if not re.search(r'[!@#$%&*]', password):
            raise ValidationError(_("A senha deve conter pelo menos um caractere especial (!@#$%&*)."))
        # Verifica sequências numéricas de 3 ou mais dígitos
        if re.search(r'(012|123|234|345|456|567|678|789|890|987|876|765|654|543|432|321|210)', password):
            raise ValidationError(_("A senha não pode conter sequências numéricas óbvias (ex: 123, 987)."))

    def get_help_text(self):
        return _(
            "Sua senha deve ter no mínimo 8 caracteres, incluindo "
            "letras maiúsculas, minúsculas, números e um dos caracteres especiais: !@#$%&*."
            "Não use sequências numéricas simples."
        )
