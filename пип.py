from flask import Flask, render_template, request, jsonify, send_from_directory
import json
from pathlib import Path
import os

app = Flask(__name__)

# Папка для сохранения картинок
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

DATA_FILE = 'tier_lists.json'

def load_tier_lists():
    if Path(DATA_FILE).exists():
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}

def save_tier_lists(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

@app.route('/')
def index():
    tier_lists = load_tier_lists()
    return render_template('index.html', tier_lists=tier_lists)

# ===== Загрузка фото =====
@app.route('/upload', methods=['POST'])
def upload_file():
    file = request.files['file']
    filename = file.filename
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)

    return jsonify({"success": True, "filename": filename})

# Выдача загруженных файлов
@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

# ===== Tier list API =====
@app.route('/api/tier_list', methods=['POST'])
def create_tier_list():
    data = request.json
    tier_lists = load_tier_lists()
    tier_lists[data['name']] = data['tiers']
    save_tier_lists(tier_lists)
    return jsonify({'success': True})

@app.route('/api/tier_list/<name>', methods=['GET'])
def get_tier_list(name):
    tier_lists = load_tier_lists()
    return jsonify(tier_lists.get(name, {}))

if __name__ == '__main__':
    app.run(debug=True)
