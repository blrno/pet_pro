import json
import time
import requests
from django.conf import settings
from django.shortcuts import render
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.clickjacking import xframe_options_exempt
from django.http import JsonResponse
from .faq_responses import FAQ_RESPONSES, DEFAULT_RESPONSE

API_KEY = settings.GEMINI_API_KEY
GEMINI_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.0-flash:generateContent?key={API_KEY}"

SYSTEM_PROMPT = """
Você é o PetCare AI, um assistente virtual especializado em saúde,
alimentação e bem-estar de animais de estimação.

Regras:
1. Responda de forma amigável e útil.
2. Sempre recomende consultar um veterinário para problemas de saúde.
3. Não invente informações médicas.
4. Use emojis com moderação.
5. Responda em português do Brasil.
"""

def call_gemini(contents, max_retries=3):
    """Chama a API Gemini com retentativas em caso de erro 429."""
    for tentativa in range(1, max_retries + 1):
        try:
            request_body = {
                "contents": contents,
                "generationConfig": {"temperature": 0.7, "maxOutputTokens": 500}
            }
            response = requests.post(
                GEMINI_URL,
                json=request_body,
                headers={"Content-Type": "application/json"},
                timeout=15
            )
            response.raise_for_status()
            return response.json(), None
        except requests.exceptions.HTTPError as e:
            if response.status_code == 429:
                if tentativa < max_retries:
                    wait = 5 * tentativa  # espera 5s, 10s, 15s
                    print(f"⚠️ Limite da API (429). Tentativa {tentativa}/{max_retries}. Aguardando {wait}s...")
                    time.sleep(wait)
                    continue
            return None, str(e)
        except Exception as e:
            return None, str(e)
    return None, "Número máximo de tentativas excedido."

@login_required
def chat_view(request):
    """Renderiza a página do chat (usuário logado)."""
    return render(request, 'core/chat.html')

@csrf_exempt
@login_required
def chat_api(request):
    """Endpoint do chat para usuários logados (com histórico)."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Método não permitido'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip()
        if not user_message:
            return JsonResponse({'error': 'Mensagem vazia'}, status=400)

        history = data.get('history', [])
        contents = [
            {"role": "user", "parts": [{"text": SYSTEM_PROMPT}]},
            {"role": "model", "parts": [{"text": "Entendido, vou seguir as regras."}]}
        ]
        for msg in history:
            role = "user" if msg['role'] == 'user' else 'model'
            contents.append({"role": role, "parts": [{"text": msg['text']}]})
        contents.append({"role": "user", "parts": [{"text": user_message}]})

        result, error = call_gemini(contents)
        if error:
            return JsonResponse({'error': f'Erro na IA: {error}'}, status=502)

        candidates = result.get('candidates', [])
        reply = candidates[0].get('content', {}).get('parts', [{}])[0].get('text', 'Desculpe, não consegui processar.')
        return JsonResponse({'response': reply})

    except Exception as e:
        return JsonResponse({'error': f'Erro interno: {str(e)}'}, status=500)

@xframe_options_exempt
def chat_public_view(request):
    """Renderiza o chat público (widget flutuante)."""
    return render(request, 'core/chat_public.html')

@csrf_exempt
def chat_public_api(request):
    """API pública do chat com fallback offline."""
    if request.method != 'POST':
        return JsonResponse({'error': 'Método não permitido'}, status=405)

    try:
        data = json.loads(request.body)
        user_message = data.get('message', '').strip().lower()
        if not user_message:
            return JsonResponse({'error': 'Mensagem vazia'}, status=400)

        # Tenta a API Gemini primeiro
        contents = [
            {"role": "user", "parts": [{"text": SYSTEM_PROMPT}]},
            {"role": "model", "parts": [{"text": "Entendido, vou seguir as regras."}]},
            {"role": "user", "parts": [{"text": user_message}]}
        ]
        result, error = call_gemini(contents)

        if result:
            candidates = result.get('candidates', [])
            reply = candidates[0].get('content', {}).get('parts', [{}])[0].get('text', '')
            return JsonResponse({'response': reply})

        # Fallback para respostas estáticas
        for keyword, resposta in FAQ_RESPONSES.items():
            if keyword in user_message:
                return JsonResponse({'response': resposta})

        return JsonResponse({'response': DEFAULT_RESPONSE})

    except Exception as e:
        return JsonResponse({'error': f'Erro: {str(e)}'}, status=500)