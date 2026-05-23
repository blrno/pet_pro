from django.contrib import admin
from .models import Cliente, Pet, Servico, Agendamento

admin.site.register(Cliente)
admin.site.register(Pet)
admin.site.register(Servico)
admin.site.register(Agendamento)