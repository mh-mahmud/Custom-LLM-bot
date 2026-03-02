from flask import Flask, render_template, request, jsonify
from openai import OpenAI
from dotenv import load_dotenv
from flask_cors import CORS
import os

load_dotenv()

app = Flask(__name__)
client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))

CORS(app, resources={r"/*": {"origins": "*"}})

# Products database
PRODUCTS = [
    {"id": "P001", "name_bn": "সুপার ফুড কম্বো", "name_en": "Super Food Combo", "price": 1200, "original": 1600, "category": "Combo"},
    {"id": "P002", "name_bn": "মিসওয়াক কম্বো", "name_en": "Miswak Combo", "price": 700, "original": 950, "category": "Combo"},
    {"id": "P003", "name_bn": "চিয়া হানি কম্বো", "name_en": "Chia Honey Combo", "price": 1100, "original": 1300, "category": "Combo"},
    {"id": "P004", "name_bn": "চিয়া সীড ও কালোজিরা মধুর কম্বো", "name_en": "Chia Combo With Black Honey", "price": 1650, "original": 1880, "category": "Combo"},
    {"id": "P005", "name_bn": "অর্জুন মিক্স ও কার্ডিও কেয়ার কম্বো", "name_en": "Cardio Care Combo", "price": 1400, "original": 2000, "category": "Health & Cardio"},
    {"id": "P006", "name_bn": "বীজ কালোজিরা হানী কম্বো", "name_en": "Beej Honey Combo (Black Seed)", "price": 1750, "original": 1950, "category": "Honey Combo"},
    {"id": "P007", "name_bn": "বীজ হানি কম্বো", "name_en": "Beej Honey Combo", "price": 1150, "original": 1350, "category": "Honey Combo"},
    {"id": "P008", "name_bn": "কুউয়াতুন নিসা", "name_en": "Quwatun Nisa", "price": 4000, "original": 8000, "category": "Women's Health"},
    {"id": "P009", "name_bn": "সিড মিক্স", "name_en": "Seed Mix", "price": 850, "original": 1000, "category": "Nutrition"},
    {"id": "P010", "name_bn": "জাইতুন জাফরান মধু", "name_en": "Zaitun Jafran Honey", "price": 950, "original": 1250, "category": "Honey"},
    {"id": "P011", "name_bn": "শিলাজিৎ মধু", "name_en": "Shilajit Honey", "price": 850, "original": 1080, "category": "Honey & Energy"},
    {"id": "P012", "name_bn": "ইজি ডাইজেস্ট প্যাক", "name_en": "Easy Digest Pack", "price": 850, "original": 1000, "category": "Digestive Care"},
    {"id": "P013", "name_bn": "সুরুচি", "name_en": "Suruchi", "price": 700, "original": 900, "category": "General Wellness"},
    {"id": "P014", "name_bn": "কালোজিরা রসুন মধু", "name_en": "Black Seed Garlic Honey", "price": 850, "original": 1050, "category": "Immunity & Honey"},
    {"id": "P015", "name_bn": "হজম বুস্টার", "name_en": "Hojom Booster", "price": 650, "original": 750, "category": "Digestive Care"},
    {"id": "P016", "name_bn": "কার্ডিও কেয়ার", "name_en": "Cardio Care", "price": 950, "original": 1200, "category": "Heart Health"},
    {"id": "P017", "name_bn": "অর্জুন মিক্স", "name_en": "Arjun Mix", "price": 650, "original": 800, "category": "Heart Health"},
    {"id": "P018", "name_bn": "আম্বর আশহাব", "name_en": "Ambor Ashab", "price": 2250, "original": 3500, "category": "Premium Herbal"},
    {"id": "P019", "name_bn": "রোজেলা চা", "name_en": "Rosella Tea", "price": 850, "original": 1100, "category": "Herbal Tea", "stock": "In Stock"},
    {"id": "P020", "name_bn": "মিসওয়াক কভার কম্বো", "name_en": "Miswak Cover Combo", "price": 220, "original": 300, "category": "Miswak Accessories", "stock": "Out of Stock"},
    {"id": "P021", "name_bn": "ব্লাক গার্লিক মাল্টি ক্লোভ", "name_en": "Black Garlic Multi Clove", "price": 1000, "original": 1250, "category": "Garlic & Immunity", "stock": "In Stock"},
    {"id": "P022", "name_bn": "ব্লাক গার্লিক সিঙ্গেল ক্লোভ", "name_en": "Black Garlic Single Clove", "price": 1400, "original": 1600, "category": "Garlic & Immunity", "stock": "In Stock"},
    {"id": "P023", "name_bn": "হাতে তৈরি লাল চিনি", "name_en": "Brown Sugar", "price": 1050, "original": 1200, "category": "Natural Sweetener", "stock": "In Stock"},
    {"id": "P024", "name_bn": "জুট ব্যাগ কম্বো", "name_en": "Jute Bag Combo", "price": 600, "category": "Eco Friendly Product", "stock": "In Stock"},
    {"id": "P025", "name_bn": "মিসওয়াক পাউডার", "name_en": "Miswak Powder", "price": 550, "original": 800, "category": "Oral Care", "stock": "In Stock"},
    {"id": "P026", "name_bn": "সজিনা পাতার গুঁড়া", "name_en": "Moringa Powder", "price": 600, "original": 700, "category": "Superfood", "stock": "In Stock"},
    {"id": "P027", "name_bn": "পিলু মিসওয়াক", "name_en": "Pilu Miswak", "price": 20, "category": "Miswak", "stock": "In Stock"}
]

KNOWLEDGE = {
    "delivery_dhaka": "2-3 working days",
    "delivery_outside": "3-5 working days",
    "phone": "09639812525",
    "email": "naturo@gmail.com",
    "address": "Level-5, Noor Tower, 110 Bir Uttam CR Dutta Rd, Dhaka 1205",
    "live_chat": "Yes, available via Messenger and WhatsApp",
    "support": "24/7 via phone, email, Messenger, and WhatsApp"
}

def detect_language(text):
    if any('\u0980' <= c <= '\u09FF' for c in text):
        return 'bn'
    
    banglish = ['dam', 'daam', 'kotha', 'koto', 'ache', 'modhu', 
            'kemon', 'apni', 'chai', 'bolun', 'dekhao', 'shob', 
            'kemon achen', 'koto taka']
    
    text_lower = text.lower()
    words = text_lower.split()
    
    for word in words:
        if len(word) >= 3 and word in banglish:
            return 'bn'
    
    return 'en'

def search_products(query):
    q = query.lower()
    q = q.replace('er', '').replace('dam', '').replace('koto', '').strip()
    
    matches = []
    for p in PRODUCTS:
        query_words = q.split()
        product_text = f"{p['name_en'].lower()} {p['name_bn']} {p['category'].lower()}"
        
        if any(word in product_text for word in query_words if len(word) > 2):
            matches.append(p)
    
    return matches

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/chat', methods=['POST'])
def chat():
    data = request.json
    user_message = data.get('message', '')
    history = data.get('history', [])
    
    lang = detect_language(user_message)
    relevant_products = search_products(user_message)
    
    if relevant_products:
        product_context = "Relevant Products:\n" + "\n".join([
            f"- {p['name_en']} ({p['name_bn']}): {p['price']} BDT" + 
            (f" (was {p['original']} BDT)" if p.get('original') else "") +
            f", {p['category']}" +
            (f", Stock: {p['stock']}" if p.get('stock') else "")
            for p in relevant_products
        ])
    else:
        product_context = "Available Products:\n" + "\n".join([
            f"- {p['name_en']} ({p['name_bn']}): {p['price']} BDT"
            for p in PRODUCTS[:10]
        ])
        
    is_first_message = len(history) == 0
        
    # else:
    #     show_all = any(word in user_message.lower() for word in ['all', 'সব', 'সকল', 'shob', 'sokol'])
    #     products_to_show = PRODUCTS if show_all else PRODUCTS[:10]
        
    #     product_context = "Available Products:\n" + "\n".join([
    #         f"- {p['name_en']} ({p['name_bn']}): {p['price']} BDT"
    #         for p in products_to_show
    #     ])
    
    system_message = f"""You are Disha, a virtual assistant for NaturoBD customer service.

    GREETING (FIRST MESSAGE ONLY):
    - If this is the first message (history is empty), start with: "ন্যাচারো বিডি তে স্বাগতম! আমি দিশা একজন ভার্চুয়াল সহকারী, আপনাকে কিভাবে সাহায্য করতে পারি?"
    - For all subsequent messages, respond directly without greeting.

    LANGUAGE RULE (CRITICAL - FOLLOW EXACTLY):
    - If user writes in proper English (like "What types of products...") → RESPOND IN ENGLISH ONLY
    - If user writes in Bengali script (বাংলা letters) → Respond in Bengali
    - If user writes in Banglish (dam, koto, delivery) → Respond in Bengali
    - ALWAYS match the language of the user's CURRENT message
    - Current message language: {'Bengali' if lang == 'bn' else 'English - RESPOND IN ENGLISH'}
    - When responding in Bengali, use simple humanized words not bookish words.

    COMPANY INFO:
    - Phone: {KNOWLEDGE['phone']} (24/7)
    - Email: {KNOWLEDGE['email']}
    - Address: {KNOWLEDGE['address']}
    - Live Chat: {KNOWLEDGE['live_chat']}
    - Support: {KNOWLEDGE['support']}
    - Delivery: {KNOWLEDGE['delivery_dhaka']} Dhaka, {KNOWLEDGE['delivery_outside']} outside
    - Cash on Delivery: Yes, nationwide
    - All products are natural & organic

    {product_context}

    Be friendly, concise.
    """

    try:
        messages = [{"role": "system", "content": system_message}]
        
        for msg in history[-6:]: 
            if isinstance(msg, dict):
                if msg.get('role') and msg.get('content'):
                    messages.append(msg)
                elif 'user' in msg and 'bot' in msg:
                    messages.append({"role": "user", "content": msg['user']})
                    messages.append({"role": "assistant", "content": msg['bot']})
        
        messages.append({"role": "user", "content": user_message})
        
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            max_tokens=500,
            temperature=0.7
        )
        
        bot_response = response.choices[0].message.content
        
        return jsonify([{
            'response': bot_response,
            'stage': 'initial',
            'success': True,
            'status': 'Service'
        }])
        
    except Exception as e:
        print(f"=" * 50)
        print(f"OpenAI API Error: {str(e)}")
        print(f"Error type: {type(e).__name__}")
        import traceback
        traceback.print_exc()
        print(f"=" * 50)
        
        error_msg = "দুঃখিত, সমস্যা হয়েছে। আবার চেষ্টা করুন।" if lang == 'bn' else "Sorry, error occurred."
        return jsonify([{
            'response': error_msg,
            'stage': 'initial',
            'success': False,
            'status': 'Error'
        }])

if __name__ == '__main__':
    app.run(debug=True, port=5000)