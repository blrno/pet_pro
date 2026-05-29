import re

with open('core/views.py', 'r') as f:
    conteudo = f.read()

conteudo = conteudo.replace(
    "servico_id = request.GET.get('servico')",
    "servico_id = request.GET.get('servico')\n    if servico_id and servico_id.isdigit():\n        servico_id = int(servico_id)\n    else:\n        servico_id = None"
)

if 'from io import BytesIO' not in conteudo:
    conteudo = 'from io import BytesIO\n' + conteudo
if 'from django.views.decorators.csrf import csrf_exempt' not in conteudo:
    conteudo = 'from django.views.decorators.csrf import csrf_exempt\n' + conteudo

funcao_reemitir = '''
@csrf_exempt
def reemitir_comprovante(request):
    if request.method != 'POST':
        return HttpResponse("Método não permitido", status=405)
    try:
        data = json.loads(request.body)
        agendamento_id = data.get('agendamento_id')
        agendamento = Agendamento.objects.get(id=agendamento_id, pet__cliente__user=request.user)
    except Exception as e:
        return HttpResponse(f"Dados inválidos: {str(e)}", status=400)

    buffer = BytesIO()
    p = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    cm = 28.35

    azul_escuro = HexColor("#1e3a8a")
    cinza_claro = HexColor("#f3f4f6")
    cinza_texto = HexColor("#4b5563")
    verde = HexColor("#059669")
    amarelo_petflow = HexColor("#f59e0b")

    p.setFillColor(azul_escuro)
    p.rect(0, height - 4*cm, width, 4*cm, fill=1, stroke=0)
    p.setFillColor(HexColor("#ffffff"))
    p.setFont("Helvetica-Bold", 22)
    p.drawCentredString(width/2, height - 2.5*cm, "COMPROVANTE DE PAGAMENTO")
    p.setFont("Helvetica", 12)
    p.drawCentredString(width/2, height - 3.2*cm, "PetFlow - Sistema de Agendamentos")

    p.setStrokeColor(amarelo_petflow)
    p.setLineWidth(2)
    p.line(2*cm, height - 4.5*cm, width - 2*cm, height - 4.5*cm)

    y = height - 6*cm
    p.setFillColor(cinza_claro)
    p.roundRect(2*cm, y - 10*cm, width - 4*cm, 10*cm, 10, fill=1, stroke=0)

    p.setFillColor(cinza_texto)
    p.setFont("Helvetica", 11)

    dados = [
        ("Data/Hora:", agendamento.criado_em.strftime("%d/%m/%Y %H:%M")),
        ("Serviço:", agendamento.servico.nome),
        ("Pet:", agendamento.pet.nome),
        ("Valor total:", f"R$ {agendamento.servico.preco:.2f}"),
        ("Forma de pagamento:", agendamento.get_forma_pagamento_display()),
        ("Parcelas:", f"{agendamento.parcelas}x" if agendamento.parcelas > 1 else "À vista"),
        ("Status:", agendamento.get_status_display()),
    ]

    y_pos = y - 1.2*cm
    for label, valor in dados:
        p.setFont("Helvetica-Bold", 11)
        p.setFillColor(azul_escuro)
        p.drawString(3*cm, y_pos, label)
        p.setFont("Helvetica", 11)
        p.setFillColor(cinza_texto)
        p.drawString(7*cm, y_pos, valor)
        y_pos -= 0.8*cm

    p.setFillColor(verde)
    p.setFont("Helvetica-Bold", 12)
    p.drawCentredString(width/2, y_pos - 1.5*cm, "✅ Pagamento Confirmado")

    p.setFont("Helvetica", 8)
    p.setFillColor(HexColor("#9ca3af"))
    p.drawCentredString(width/2, 2*cm, "Este comprovante é válido como confirmação de pagamento.")
    p.drawCentredString(width/2, 1.5*cm, "PetFlow © 2026 - Todos os direitos reservados.")

    p.showPage()
    p.save()

    buffer.seek(0)
    response = HttpResponse(buffer, content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="comprovante_petflow_{agendamento.id}.pdf"'
    return response
'''

conteudo += funcao_reemitir

with open('core/views.py', 'w') as f:
    f.write(conteudo)

print("✅ views.py atualizado com sucesso!")
