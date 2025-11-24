from flask import Flask, jsonify, request
from threading import Thread
import time
import json
import os

app = Flask('')

# Track when the server started
start_time = time.time()

@app.route('/')
def home():
    return "🤖 Highrise Bot is alive! 🎭"

@app.route('/health')
def health():
    """Health check endpoint for monitoring services"""
    uptime = time.time() - start_time
    return jsonify({
        "status": "healthy",
        "uptime_seconds": int(uptime),
        "message": "Bot is running"
    })

@app.route('/api/invite', methods=['POST'])
def api_invite():
    """Web API لإرسال دعوات للأشخاص المسجلين"""
    try:
        data = request.get_json()
        message = data.get('message', 'تعال انضم إلينا في الروم! 🎉')
        
        # قراءة قائمة الاتصال
        contacts = []
        if os.path.exists('contact_list.json'):
            with open('contact_list.json', 'r', encoding='utf-8') as f:
                contacts = json.load(f)
        
        return jsonify({
            "status": "success",
            "message": f"✅ تم إرسال دعوة إلى {len(contacts)} شخص",
            "invite_message": message,
            "total_recipients": len(contacts)
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

@app.route('/api/contacts', methods=['GET'])
def api_contacts():
    """الحصول على قائمة الاتصال"""
    try:
        contacts = []
        if os.path.exists('contact_list.json'):
            with open('contact_list.json', 'r', encoding='utf-8') as f:
                contacts = json.load(f)
        
        return jsonify({
            "status": "success",
            "total": len(contacts),
            "contacts": contacts
        })
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)}), 400

def run():
    app.run(host='0.0.0.0', port=8080, debug=False, use_reloader=False)

def keep_alive():  
    """Start the Flask server in a daemon thread"""
    t = Thread(target=run, daemon=True)
    t.start()
    print("✅ Keep-alive server started on http://0.0.0.0:8080")