from django.db import models
from django.contrib.auth.models import User
from django.db.models.signals import post_save
from django.dispatch import receiver

class Cliente(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='cliente', verbose_name='Usuário')
    nome = models.CharField(max_length=100)
    telefone = models.CharField(max_length=20)
    email = models.EmailField(blank=True, null=True)
    endereco = models.TextField(blank=True, null=True)
    foto = models.ImageField(upload_to='clientes/', blank=True, null=True, verbose_name='Foto de perfil')

    def __str__(self):
        return self.nome

class Pet(models.Model):
    cliente = models.ForeignKey(Cliente, on_delete=models.CASCADE, related_name='pets', verbose_name='Dono')
    nome = models.CharField(max_length=50)
    especie = models.CharField(max_length=30)
    raca = models.CharField(max_length=50, blank=True, null=True)
    idade = models.IntegerField(blank=True, null=True)
    foto = models.ImageField(upload_to='pets/', blank=True, null=True, verbose_name='Foto do pet')

    def __str__(self):
        return f"{self.nome} ({self.especie})"

class Servico(models.Model):
    nome = models.CharField(max_length=100)
    preco = models.DecimalField(max_digits=8, decimal_places=2)
    duracao_media = models.IntegerField(help_text="Duração em minutos")

    def __str__(self):
        return self.nome

class Agendamento(models.Model):
    STATUS_CHOICES = [
        ('agendado', 'Agendado'),
        ('em_andamento', 'Em andamento'),
        ('concluido', 'Concluído'),
        ('cancelado', 'Cancelado'),
    ]
    FORMA_PAGAMENTO_CHOICES = [
        ('dinheiro', 'Dinheiro'),
        ('debito', 'Cartão de Débito'),
        ('credito', 'Cartão de Crédito'),
        ('pix', 'Pix'),
    ]
    PARCELAS_CHOICES = [(1, '1x'), (2, '2x'), (3, '3x'), (4, '4x')]

    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    servico = models.ForeignKey(Servico, on_delete=models.CASCADE)
    data = models.DateField()
    hora = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='agendado')
    forma_pagamento = models.CharField(max_length=20, choices=FORMA_PAGAMENTO_CHOICES, default='dinheiro', verbose_name='Forma de pagamento')
    parcelas = models.IntegerField(choices=PARCELAS_CHOICES, default=1, verbose_name='Parcelas')
    observacao = models.TextField(blank=True, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)

    def valor_parcela(self):
        if self.forma_pagamento == 'credito' and self.parcelas > 1:
            return round(self.servico.preco / self.parcelas, 2)
        return None

    def __str__(self):
        return f"{self.pet.nome} - {self.servico.nome} em {self.data} às {self.hora}"

@receiver(post_save, sender=User)
def criar_cliente_para_usuario(sender, instance, created, **kwargs):
    if created:
        Cliente.objects.get_or_create(user=instance, defaults={'nome': instance.username, 'email': instance.email})
