import io
from django.http import FileResponse
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import date
from .models import Agendamento, Servico
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm

@login_required
def checkout(request):
    cliente = request.user.cliente
    servicos = Servico.objects.all()
    if request.method == 'POST':
        servico_id = request.POST.get('servico')
        forma_pagamento = request.POST.get('forma_pagamento')
        parcelas = int(request.POST.get('parcelas', 1))
        bandeira = request.POST.get('bandeira', '')
        servico = get_object_or_404(Servico, pk=servico_id)
        valor_total = float(servico.preco)
        if forma_pagamento == 'credito' and parcelas > 1:
            valor_parcela = round(valor_total / parcelas, 2)
        else:
            valor_parcela = valor_total

        buffer = io.BytesIO()
        p = canvas.Canvas(buffer, pagesize=A4)
        width, height = A4

        p.setFont("Helvetica-Bold", 16)
        p.drawString(2*cm, height - 2*cm, "🐾 PetFlow - Comprovante de Pagamento")
        p.line(2*cm, height - 2.2*cm, width - 2*cm, height - 2.2*cm)

        p.setFont("Helvetica", 12)
        y = height - 4.5*cm
        for rotulo, valor in [
            ("Cliente", cliente.nome),
            ("Data", date.today().strftime('%d/%m/%Y')),
            ("Serviço", servico.nome),
            ("Valor Total", f"R$ {valor_total:.2f}"),
            ("Forma de Pagamento", f"{'Cartão de Crédito' if forma_pagamento == 'credito' else 'Cartão de Débito' if forma_pagamento == 'debito' else 'Pix'}{' (' + bandeira + ')' if bandeira else ''}"),
        ]:
            p.drawString(2*cm, y, f"{rotulo}: {valor}")
            y -= 1.2*cm

        if forma_pagamento == 'credito' and parcelas > 1:
            p.drawString(2*cm, y, f"Parcelas: {parcelas}x de R$ {valor_parcela:.2f}")

        p.setFont("Helvetica-Oblique", 8)
        p.drawString(2*cm, 2*cm, "PetFlow © 2026 - Comprovante gerado automaticamente.")

        p.showPage()
        p.save()
        buffer.seek(0)
        return FileResponse(buffer, as_attachment=True, filename=f"comprovante_{cliente.nome}_{servico.nome}.pdf")

    return render(request, 'core/checkout.html', {'servicos': servicos})

@login_required
def comprovante_agendamento(request, pk):
    agendamento = get_object_or_404(Agendamento, pk=pk, pet__cliente=request.user.cliente)
    cliente = request.user.cliente
    servico = agendamento.servico
    pet = agendamento.pet
    valor_total = float(servico.preco)
    parcelas = agendamento.parcelas
    forma_pagamento = agendamento.forma_pagamento
    if forma_pagamento == 'credito' and parcelas > 1:
        valor_parcela = round(valor_total / parcelas, 2)
    else:
        valor_parcela = valor_total

    buffer = io.BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    p.setFont("Helvetica-Bold", 16)
    p.drawString(2*cm, height - 2*cm, "🐾 PetFlow - Comprovante de Agendamento")
    p.line(2*cm, height - 2.2*cm, width - 2*cm, height - 2.2*cm)

    p.setFont("Helvetica", 12)
    y = height - 4.5*cm
    for rotulo, valor in [
        ("Cliente", cliente.nome),
        ("Pet", f"{pet.nome} ({pet.especie})"),
        ("Serviço", servico.nome),
        ("Data/Hora", f"{agendamento.data.strftime('%d/%m/%Y')} às {agendamento.hora.strftime('%H:%M')}"),
        ("Valor Total", f"R$ {valor_total:.2f}"),
        ("Forma de Pagamento", agendamento.get_forma_pagamento_display()),
    ]:
        p.drawString(2*cm, y, f"{rotulo}: {valor}")
        y -= 1.2*cm

    if forma_pagamento == 'credito' and parcelas > 1:
        p.drawString(2*cm, y, f"Parcelas: {parcelas}x de R$ {valor_parcela:.2f}")

    p.setFont("Helvetica-Oblique", 8)
    p.drawString(2*cm, 2*cm, "PetFlow © 2026 - Comprovante gerado automaticamente.")

    p.showPage()
    p.save()
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f"comprovante_{pet.nome}_{servico.nome}.pdf")
