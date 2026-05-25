import re
import requests
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
from datetime import date
from django.contrib.auth.models import User
from .models import Agendamento, Cliente, Pet, Servico
from .forms import AgendamentoForm, ClienteForm, PetForm, ServicoForm, UserRegisterForm

@login_required
def dashboard(request):
    weather = {'temperature': '--', 'windspeed': '--', 'weathercode': 0}
    try:
        lat, lon = -1.455833, -48.503887
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        resp = requests.get(url, timeout=5)
        resp.raise_for_status()
        data = resp.json()
        current = data.get('current_weather', {})
        weather['temperature'] = current.get('temperature', '--')
        weather['windspeed'] = current.get('windspeed', '--')
        weather['weathercode'] = current.get('weathercode', 0)
    except:
        pass

    news = [
        {'title': 'Cães podem detectar emoções humanas, diz estudo', 'url': 'https://exame.com/ciencia/caes-podem-detectar-emocoes-humanas-diz-estudo/', 'image': ''},
        {'title': 'Alimentação natural para pets ganha adeptos', 'url': 'https://www.petlove.com.br/alimentacao-natural', 'image': ''},
        {'title': 'Gatos são tão apegados aos donos quanto cachorros', 'url': 'https://www.nationalgeographic.com/animals/article/cats-attachment-owners-dogs-study', 'image': ''},
    ]
    try:
        dog_resp = requests.get('https://dog.ceo/api/breeds/image/random', timeout=3)
        if dog_resp.ok:
            news[0]['image'] = dog_resp.json().get('message', '')
    except:
        pass
    try:
        cat_resp = requests.get('https://api.thecatapi.com/v1/images/search?size=thumb', timeout=3)
        if cat_resp.ok:
            cat_data = cat_resp.json()
            if cat_data:
                news[2]['image'] = cat_data[0].get('url', '')
    except:
        pass

    if request.user.is_superuser:
        agendamentos = Agendamento.objects.filter(data=date.today()).order_by('hora')
        total_agendados = Agendamento.objects.filter(status='agendado').count()
        total_concluidos = Agendamento.objects.filter(status='concluido').count()
        total_cancelados = Agendamento.objects.filter(status='cancelado').count()
        total_clientes = Cliente.objects.count()
        total_pets = Pet.objects.count()
    else:
        cliente = request.user.cliente
        agendamentos = Agendamento.objects.filter(pet__cliente=cliente, data=date.today()).order_by('hora')
        total_agendados = Agendamento.objects.filter(pet__cliente=cliente, status='agendado').count()
        total_concluidos = Agendamento.objects.filter(pet__cliente=cliente, status='concluido').count()
        total_cancelados = Agendamento.objects.filter(pet__cliente=cliente, status='cancelado').count()
        total_clientes = 1
        total_pets = Pet.objects.filter(cliente=cliente).count()

    return render(request, 'core/dashboard.html', {
        'agendamentos': agendamentos,
        'total_agendados': total_agendados,
        'total_concluidos': total_concluidos,
        'total_cancelados': total_cancelados,
        'total_clientes': total_clientes,
        'total_pets': total_pets,
        'weather': weather,
        'news': news,
    })

@login_required
def lista_agendamentos(request):
    if request.user.is_superuser:
        agendamentos = Agendamento.objects.select_related('pet', 'servico').all()
    else:
        agendamentos = Agendamento.objects.filter(pet__cliente=request.user.cliente).select_related('pet', 'servico')
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    data_inicio = request.GET.get('data_inicio', '')
    data_fim = request.GET.get('data_fim', '')
    if query:
        agendamentos = agendamentos.filter(Q(pet__nome__icontains=query) | Q(servico__nome__icontains=query))
    if status_filter:
        agendamentos = agendamentos.filter(status=status_filter)
    if data_inicio:
        agendamentos = agendamentos.filter(data__gte=data_inicio)
    if data_fim:
        agendamentos = agendamentos.filter(data__lte=data_fim)
    agendamentos = agendamentos.order_by('-data', '-hora')
    return render(request, 'core/lista_agendamentos.html', {
        'agendamentos': agendamentos, 'query': query, 'status_filter': status_filter,
        'data_inicio': data_inicio, 'data_fim': data_fim,
    })

@login_required
def novo_agendamento(request):
    if request.method == 'POST':
        form = AgendamentoForm(request.POST, cliente=request.user.cliente if not request.user.is_superuser else None)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agendamento criado com sucesso!')
            return redirect('lista_agendamentos')
    else:
        form = AgendamentoForm(cliente=request.user.cliente if not request.user.is_superuser else None)
    return render(request, 'core/novo_agendamento.html', {'form': form})

@login_required
def editar_agendamento(request, pk):
    if request.user.is_superuser:
        agendamento = get_object_or_404(Agendamento, pk=pk)
    else:
        agendamento = get_object_or_404(Agendamento, pk=pk, pet__cliente=request.user.cliente)
    if request.method == 'POST':
        form = AgendamentoForm(request.POST, instance=agendamento, cliente=request.user.cliente if not request.user.is_superuser else None)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agendamento atualizado!')
            return redirect('lista_agendamentos')
    else:
        form = AgendamentoForm(instance=agendamento, cliente=request.user.cliente if not request.user.is_superuser else None)
    return render(request, 'core/editar_agendamento.html', {'form': form})

@login_required
def excluir_agendamento(request, pk):
    if request.user.is_superuser:
        agendamento = get_object_or_404(Agendamento, pk=pk)
    else:
        agendamento = get_object_or_404(Agendamento, pk=pk, pet__cliente=request.user.cliente)
    if request.method == 'POST':
        agendamento.delete()
        messages.success(request, 'Agendamento excluído!')
        return redirect('lista_agendamentos')
    return render(request, 'core/excluir_agendamento.html', {'agendamento': agendamento})

@login_required
def lista_clientes(request):
    if request.user.is_superuser:
        clientes = Cliente.objects.all().order_by('nome')
        return render(request, 'core/lista_clientes.html', {'clientes': clientes})
    else:
        cliente = request.user.cliente
        return render(request, 'core/lista_clientes.html', {'clientes': [cliente]})

@login_required
def novo_cliente(request):
    return redirect('editar_cliente', pk=request.user.cliente.pk)

@login_required
def editar_cliente(request, pk):
    if request.user.is_superuser:
        cliente = get_object_or_404(Cliente, pk=pk)
    else:
        cliente = get_object_or_404(Cliente, pk=pk, user=request.user)
    if request.method == 'POST':
        form = ClienteForm(request.POST, request.FILES, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Perfil atualizado com sucesso!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'core/editar_cliente.html', {'form': form})

@login_required
def excluir_cliente(request, pk):
    if request.user.is_superuser:
        cliente = get_object_or_404(Cliente, pk=pk)
    else:
        cliente = get_object_or_404(Cliente, pk=pk, user=request.user)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente excluído!')
        return redirect('lista_clientes')
    return render(request, 'core/excluir_cliente.html', {'cliente': cliente})

@login_required
def lista_pets(request):
    if request.user.is_superuser:
        pets = Pet.objects.all().order_by('nome')
    else:
        pets = Pet.objects.filter(cliente=request.user.cliente).order_by('nome')
    return render(request, 'core/lista_pets.html', {'pets': pets})

@login_required
def novo_pet(request):
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            if not request.user.is_superuser:
                pet.cliente = request.user.cliente
            pet.save()
            messages.success(request, 'Pet cadastrado!')
            return redirect('lista_pets')
    else:
        form = PetForm()
    return render(request, 'core/novo_pet.html', {'form': form})

@login_required
def editar_pet(request, pk):
    if request.user.is_superuser:
        pet = get_object_or_404(Pet, pk=pk)
    else:
        pet = get_object_or_404(Pet, pk=pk, cliente=request.user.cliente)
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES, instance=pet)
        if form.is_valid():
            form.save()
            messages.success(request, 'Pet atualizado!')
            return redirect('lista_pets')
    else:
        form = PetForm(instance=pet)
    return render(request, 'core/editar_pet.html', {'form': form})

@login_required
def excluir_pet(request, pk):
    if request.user.is_superuser:
        pet = get_object_or_404(Pet, pk=pk)
    else:
        pet = get_object_or_404(Pet, pk=pk, cliente=request.user.cliente)
    if request.method == 'POST':
        pet.delete()
        messages.success(request, 'Pet excluído!')
        return redirect('lista_pets')
    return render(request, 'core/excluir_pet.html', {'pet': pet})

@login_required
def lista_servicos(request):
    servicos = Servico.objects.all().order_by('nome')
    return render(request, 'core/lista_servicos.html', {'servicos': servicos})

@login_required
def novo_servico(request):
    if request.method == 'POST':
        form = ServicoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Serviço cadastrado!')
            return redirect('lista_servicos')
    else:
        form = ServicoForm()
    return render(request, 'core/novo_servico.html', {'form': form})

@login_required
def editar_servico(request, pk):
    servico = get_object_or_404(Servico, pk=pk)
    if request.method == 'POST':
        form = ServicoForm(request.POST, instance=servico)
        if form.is_valid():
            form.save()
            messages.success(request, 'Serviço atualizado!')
            return redirect('lista_servicos')
    else:
        form = ServicoForm(instance=servico)
    return render(request, 'core/editar_servico.html', {'form': form})

@login_required
def excluir_servico(request, pk):
    servico = get_object_or_404(Servico, pk=pk)
    if request.method == 'POST':
        servico.delete()
        messages.success(request, 'Serviço excluído!')
        return redirect('lista_servicos')
    return render(request, 'core/excluir_servico.html', {'servico': servico})

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            Cliente.objects.get_or_create(user=user, defaults={'nome': user.username, 'email': user.email})
            login(request, user)
            messages.success(request, '🐶 Usuário registrado com sucesso!')
            return redirect('dashboard')
        else:
            return render(request, 'registration/register.html', {'form': form})
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})

from django.contrib.auth.views import LoginView
from django.conf import settings

class CustomLoginView(LoginView):
    def form_valid(self, form):
        remember = self.request.POST.get('remember')
        if remember:
            self.request.session.set_expiry(settings.SESSION_COOKIE_AGE or 2592000)
        else:
            self.request.session.set_expiry(0)
        return super().form_valid(form)

from django.http import JsonResponse

def dashboard_data(request):
    cliente = request.user.cliente
    hoje = date.today()
    data = {
        'agendados': Agendamento.objects.filter(pet__cliente=cliente, status='agendado').count(),
        'concluidos': Agendamento.objects.filter(pet__cliente=cliente, status='concluido').count(),
        'cancelados': Agendamento.objects.filter(pet__cliente=cliente, status='cancelado').count(),
        'clientes': 1,
        'pets': Pet.objects.filter(cliente=cliente).count(),
        'hoje': Agendamento.objects.filter(pet__cliente=cliente, data=hoje).count(),
    }
    return JsonResponse(data)

def check_username(request):
    username = request.GET.get('username', '').strip()
    if not username:
        return JsonResponse({'available': False, 'error': 'Nome de usuário vazio.'})
    if len(username) > 12:
        return JsonResponse({'available': False, 'error': 'Máximo 12 caracteres.'})
    if ' ' in username:
        return JsonResponse({'available': False, 'error': 'Não use espaços.'})
    if not re.match(r'^[a-zA-Z0-9_]+$', username):
        return JsonResponse({'available': False, 'error': 'Apenas letras, números e sublinhados.'})
    exists = User.objects.filter(username=username).exists()
    if exists:
        return JsonResponse({'available': False, 'error': 'Este nome de usuário já está em uso.'})
    return JsonResponse({'available': True, 'error': ''})

def teste_puro(request):
    return render(request, 'core/teste_puro.html')
