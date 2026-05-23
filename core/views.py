from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from django.contrib import messages
from django.db.models import Q
from datetime import date
from .models import Agendamento, Cliente, Pet
from .forms import AgendamentoForm, ClienteForm, PetForm, UserRegisterForm

@login_required
def dashboard(request):
    hoje = date.today()
    agendamentos = Agendamento.objects.filter(data=hoje).order_by('hora')
    total_agendados = Agendamento.objects.filter(status='agendado').count()
    total_concluidos = Agendamento.objects.filter(status='concluido').count()
    total_cancelados = Agendamento.objects.filter(status='cancelado').count()
    total_clientes = Cliente.objects.count()
    total_pets = Pet.objects.count()
    return render(request, 'core/dashboard.html', {
        'agendamentos': agendamentos,
        'total_agendados': total_agendados,
        'total_concluidos': total_concluidos,
        'total_cancelados': total_cancelados,
        'total_clientes': total_clientes,
        'total_pets': total_pets,
    })

@login_required
def lista_agendamentos(request):
    query = request.GET.get('q', '')
    status_filter = request.GET.get('status', '')
    data_inicio = request.GET.get('data_inicio', '')
    data_fim = request.GET.get('data_fim', '')

    agendamentos = Agendamento.objects.select_related('pet', 'servico').all().order_by('-data', '-hora')
    if query:
        agendamentos = agendamentos.filter(
            Q(pet__nome__icontains=query) | Q(servico__nome__icontains=query)
        )
    if status_filter:
        agendamentos = agendamentos.filter(status=status_filter)
    if data_inicio:
        agendamentos = agendamentos.filter(data__gte=data_inicio)
    if data_fim:
        agendamentos = agendamentos.filter(data__lte=data_fim)

    return render(request, 'core/lista_agendamentos.html', {
        'agendamentos': agendamentos,
        'query': query,
        'status_filter': status_filter,
        'data_inicio': data_inicio,
        'data_fim': data_fim,
    })

@login_required
def novo_agendamento(request):
    if request.method == 'POST':
        form = AgendamentoForm(request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agendamento criado com sucesso!')
            return redirect('lista_agendamentos')
    else:
        form = AgendamentoForm()
    return render(request, 'core/novo_agendamento.html', {'form': form})

@login_required
def editar_agendamento(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    if request.method == 'POST':
        form = AgendamentoForm(request.POST, instance=agendamento)
        if form.is_valid():
            form.save()
            messages.success(request, 'Agendamento atualizado!')
            return redirect('lista_agendamentos')
    else:
        form = AgendamentoForm(instance=agendamento)
    return render(request, 'core/editar_agendamento.html', {'form': form})

@login_required
def excluir_agendamento(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk)
    if request.method == 'POST':
        agendamento.delete()
        messages.success(request, 'Agendamento excluído!')
        return redirect('lista_agendamentos')
    return render(request, 'core/excluir_agendamento.html', {'agendamento': agendamento})

@login_required
def lista_clientes(request):
    clientes = Cliente.objects.all().order_by('nome')
    return render(request, 'core/lista_clientes.html', {'clientes': clientes})

@login_required
def novo_cliente(request):
    if request.method == 'POST':
        form = ClienteForm(request.POST)
        if form.is_valid():
            cliente = form.save(commit=False)
            cliente.user = request.user
            cliente.save()
            messages.success(request, 'Cliente cadastrado!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm()
    return render(request, 'core/novo_cliente.html', {'form': form})

@login_required
def editar_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        form = ClienteForm(request.POST, instance=cliente)
        if form.is_valid():
            form.save()
            messages.success(request, 'Cliente atualizado!')
            return redirect('lista_clientes')
    else:
        form = ClienteForm(instance=cliente)
    return render(request, 'core/editar_cliente.html', {'form': form})

@login_required
def excluir_cliente(request, pk):
    cliente = get_object_or_404(Cliente, pk=pk)
    if request.method == 'POST':
        cliente.delete()
        messages.success(request, 'Cliente excluído!')
        return redirect('lista_clientes')
    return render(request, 'core/excluir_cliente.html', {'cliente': cliente})

@login_required
def lista_pets(request):
    # Mostra apenas os pets do cliente vinculado ao usuário logado
    pets = Pet.objects.filter(cliente=request.user.cliente).order_by('nome')
    return render(request, 'core/lista_pets.html', {'pets': pets})

@login_required
def novo_pet(request):
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            pet.cliente = request.user.cliente
            pet.save()
            messages.success(request, 'Pet cadastrado!')
            return redirect('lista_pets')
    else:
        form = PetForm()
    return render(request, 'core/novo_pet.html', {'form': form})

@login_required
def editar_pet(request, pk):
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
    pet = get_object_or_404(Pet, pk=pk, cliente=request.user.cliente)
    if request.method == 'POST':
        pet.delete()
        messages.success(request, 'Pet excluído!')
        return redirect('lista_pets')
    return render(request, 'core/excluir_pet.html', {'pet': pet})

def register(request):
    if request.method == 'POST':
        form = UserRegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            # Cria automaticamente um Cliente vinculado ao novo usuário
            Cliente.objects.create(
                user=user,
                nome=user.username,
                email=user.email
            )
            login(request, user)
            messages.success(request, 'Conta criada com sucesso!')
            return redirect('dashboard')
    else:
        form = UserRegisterForm()
    return render(request, 'registration/register.html', {'form': form})