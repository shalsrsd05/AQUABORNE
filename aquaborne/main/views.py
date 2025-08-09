from django.shortcuts import render
from django.http import JsonResponse
import json
from django.views.decorators.csrf import csrf_exempt

def welcome_view(request):
    return render(request, 'welcome.html')

def aquabot_view(request):
    return render(request, 'chatbot.html')

QUESTIONS = [
    "Please enter your village name or pincode.",
    "What type of water do you use? (Well/Borewell/River/Tank)",
    "Do you treat water before using? (Yes/No)",
    "Has there been heavy rainfall recently? (Yes/No)",
    "Is there any water contamination in your area? (Yes/No/Not Sure)",
    "What symptoms do you or others have? (Fever, Diarrhea, Vomiting, Dehydration, etc.)",
    "What is the age of the affected person?"
]

@csrf_exempt
def aquabot_reply(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        msg = data.get('message', '').strip().lower()

        greetings = ['hi', 'hello', 'hey', 'hii', 'hiii']
        thanks = ['thanks', 'thank you']
        goodbyes = ['bye', 'goodbye', 'see you']

        # Handle greeting
        if msg in greetings:
            request.session['chat_state'] = 0
            request.session['user_data'] = []
            return JsonResponse({'response': " Hello! I'm AquaBorne Bot. I'm here to help assess waterborne health risks. Let's begin!\n\n" + QUESTIONS[0]})

        # Handle thank you or bye
        if msg in thanks:
            return JsonResponse({'response': " You're welcome! Stay safe and drink clean water."})
        if msg in goodbyes:
            return JsonResponse({'response': " Take care! Goodbye!"})

        # If not greeted, prompt to start
        if 'chat_state' not in request.session:
            return JsonResponse({'response': "👋 Please say 'Hi' to start the diagnosis."})

        # Normal Q&A Flow
        state = request.session['chat_state']
        user_data = request.session['user_data']

        # Store user answer
        user_data.append(msg)
        request.session['user_data'] = user_data
        request.session['chat_state'] = state + 1

        if state + 1 < len(QUESTIONS):
            return JsonResponse({'response': QUESTIONS[state + 1]})

        # If all questions answered
        if len(user_data) == len(QUESTIONS):
            location, source, treatment, rainfall, sanitation, symptoms, age = user_data

            healthy_phrases = ["no symptoms", "no problem", "i'm fine", "i feel okay", "none", "nothing", "no issue"]

            if any(phrase in symptoms for phrase in healthy_phrases):
                final_msg = (
                    f"📍 <b>Location:</b> {location}<br>"
                    f"💧 <b>Water Source:</b> {source}<br>"
                    f"🚿 <b>Water Treatment:</b> {treatment}<br>"
                    f"🌧️ <b>Recent Rainfall:</b> {rainfall}<br>"
                    f"⚠️ <b>Sanitation Status:</b> {sanitation}<br>"
                    f"👤 <b>Age Group:</b> {age}<br><br>"
                    f"<b>✅ Health Status:</b> You seem healthy! 😊<br>"
                    f"<b>🔍 Note:</b> For proper diagnosis, please consult a healthcare professional if needed."
                )
            else:
                if "diarrhea" in symptoms or "vomit" in symptoms:
                    disease = "Cholera or Gastroenteritis"
                elif "fever" in symptoms:
                    disease = "Typhoid or Hepatitis A"
                else:
                    disease = "Uncertain - needs further diagnosis"

                final_msg = (
                    f"📍 <b>Location:</b> {location}<br>"
                    f"💧 <b>Water Source:</b> {source}<br>"
                    f"🚿 <b>Water Treatment:</b> {treatment}<br>"
                    f"🌧️ <b>Recent Rainfall:</b> {rainfall}<br>"
                    f"⚠️ <b>Sanitation Status:</b> {sanitation}<br>"
                    f"🤒 <b>Symptoms:</b> {symptoms}<br>"
                    f"👤 <b>Age Group:</b> {age}<br><br>"
                    f"<b>🩺 Possible Disease:</b> {disease}<br><br>"
                    f"<b>✅ Recommendation:</b><br>"
                    f"• Boil or filter drinking water.<br>"
                    f"• Maintain hygiene and avoid street food.<br>"
                    f"• Seek medical help if symptoms persist."
                )

            # Reset session
            del request.session['chat_state']
            del request.session['user_data']

            return JsonResponse({'response': final_msg})

        # Safety reset
        request.session['chat_state'] = 0
        request.session['user_data'] = []
        return JsonResponse({'response': QUESTIONS[0]})
