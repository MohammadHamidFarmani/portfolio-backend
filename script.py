from flask import Flask, jsonify, request, abort, send_from_directory
from flask_cors import CORS
import os
import json
import uuid
from werkzeug.utils import secure_filename

app = Flask(__name__)
CORS(app, origins="*")

# Configuration
UPLOAD_FOLDER = 'uploads'
DATA_FILE = 'projects.json'
CONTACT_FILE = 'contact.json'
PASSWORD_FILE = 'password.json'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp', 'bmp', 'svg', 'ico'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

def load_projects():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return get_default_projects()
    return get_default_projects()

def save_projects(projects):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(projects, f, indent=2, ensure_ascii=False)

def load_contact():
    if os.path.exists(CONTACT_FILE):
        try:
            with open(CONTACT_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return get_default_contact()
    return get_default_contact()

def save_contact(contact):
    with open(CONTACT_FILE, 'w', encoding='utf-8') as f:
        json.dump(contact, f, indent=2, ensure_ascii=False)

def load_password():
    if os.path.exists(PASSWORD_FILE):
        try:
            with open(PASSWORD_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return data.get('password', 'Hamid1390')
        except:
            return 'Hamid1390'
    return 'Hamid1390'

def save_password(password):
    with open(PASSWORD_FILE, 'w', encoding='utf-8') as f:
        json.dump({'password': password}, f, indent=2)

def get_default_projects():
    return [
        {"id": 1, "name": "E-Commerce Platform", "days": 5, "price": "$4,500", "detail": "A comprehensive e-commerce solution with user authentication, product catalog, shopping cart, and payment integration.", "tech": ["React", "Node.js", "MongoDB", "Stripe"], "features": ["User Authentication", "Product Catalog", "Shopping Cart", "Payment Integration", "Admin Dashboard"], "client": "ShopTech Solutions", "role": "Lead Full Stack Developer", "liveLink": "https://example-ecommerce.com", "images": ["https://picsum.photos/seed/a1/600/400", "https://picsum.photos/seed/b2/600/400", "https://picsum.photos/seed/c3/600/400"]},
        {"id": 2, "name": "AI Dashboard", "days": 14, "price": "$5,800", "detail": "Interactive analytics dashboard with real-time data visualization, custom reporting, and advanced filtering capabilities.", "tech": ["Python", "React", "TensorFlow", "D3.js"], "features": ["Data Visualization", "Real-time Updates", "Custom Reports", "Advanced Filtering"], "client": "DataViz Enterprise", "role": "Senior Full Stack Developer", "liveLink": "https://example-analytics.com", "images": ["https://picsum.photos/seed/d4/600/400", "https://picsum.photos/seed/e5/600/400"]},
        {"id": 3, "name": "Eco Tracker", "days": 8, "price": "$3,200", "detail": "Mobile-first webapp for tracking environmental impact with gamification features and real-time collaboration.", "tech": ["JavaScript", "Firebase", "Chart.js", "PWA"], "features": ["Environmental Tracking", "Gamification", "Real-time Collaboration", "Mobile-first Design"], "client": "GreenTech Solutions", "role": "Frontend Lead Developer", "liveLink": "https://example-eco.com", "images": ["https://picsum.photos/seed/f6/600/400"]}
    ]

def get_default_contact():
    return {
        "email": "hamid@email.com",
        "phone": "+1234567890",
        "instagram": "@hamid_dev",
        "linkedin": "hamid-dev"
    }

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

projects = load_projects()
contact_info = load_contact()
admin_password = load_password()

@app.route('/projects', methods=['GET'])
def get_projects():
    return jsonify(projects)

@app.route('/projects/<int:pid>', methods=['GET'])
def get_project(pid):
    p = next((p for p in projects if p['id'] == pid), None)
    if p is None:
        abort(404)
    return jsonify(p)

@app.route('/projects', methods=['POST'])
def add_project():
    global projects
    data = request.get_json()
    if not data or not all(k in data for k in ('name', 'days', 'price', 'detail')):
        abort(400, "Missing required fields")
    
    max_id = max([p['id'] for p in projects]) if projects else 0
    new_project = {
        "id": max_id + 1,
        "name": data['name'],
        "days": data['days'],
        "price": data['price'],
        "detail": data['detail'],
        "tech": data.get('tech', ['HTML', 'CSS', 'JavaScript']),
        "features": data.get('features', ['Feature 1', 'Feature 2']),
        "client": data.get('client', ''),
        "role": data.get('role', ''),
        "liveLink": data.get('liveLink', '#'),
        "images": data.get('images', ['https://picsum.photos/seed/default/600/400'])
    }
    projects.append(new_project)
    save_projects(projects)
    return jsonify(new_project), 201

@app.route('/projects/<int:pid>', methods=['PUT'])
def update_project(pid):
    global projects
    data = request.get_json()
    p = next((p for p in projects if p['id'] == pid), None)
    if p is None:
        abort(404)
    
    p['name'] = data.get('name', p['name'])
    p['days'] = data.get('days', p['days'])
    p['price'] = data.get('price', p['price'])
    p['detail'] = data.get('detail', p['detail'])
    p['tech'] = data.get('tech', p.get('tech', ['HTML', 'CSS', 'JavaScript']))
    p['features'] = data.get('features', p.get('features', ['Feature 1', 'Feature 2']))
    p['client'] = data.get('client', p.get('client', ''))
    p['role'] = data.get('role', p.get('role', ''))
    p['liveLink'] = data.get('liveLink', p.get('liveLink', '#'))
    p['images'] = data.get('images', p.get('images', ['https://picsum.photos/seed/default/600/400']))
    
    save_projects(projects)
    return jsonify(p)

@app.route('/projects/<int:pid>', methods=['DELETE'])
def delete_project(pid):
    global projects
    projects = [p for p in projects if p['id'] != pid]
    save_projects(projects)
    return '', 204

@app.route('/contact', methods=['GET'])
def get_contact():
    return jsonify(contact_info)

@app.route('/contact', methods=['POST'])
def update_contact():
    global contact_info
    data = request.get_json()
    if data:
        contact_info.update(data)
        save_contact(contact_info)
    return jsonify(contact_info)

@app.route('/password', methods=['GET'])
def get_password():
    return jsonify({'password': admin_password})

@app.route('/password', methods=['POST'])
def update_password():
    global admin_password
    data = request.get_json()
    if not data or 'currentPassword' not in data or 'newPassword' not in data:
        abort(400, "Missing current or new password")
    
    if data['currentPassword'] != admin_password:
        return jsonify({'error': 'Current password is incorrect'}), 401
    
    admin_password = data['newPassword']
    save_password(admin_password)
    return jsonify({'message': 'Password updated successfully'}), 200

@app.route('/upload', methods=['POST', 'OPTIONS'])
def upload_images():
    if request.method == 'OPTIONS':
        response = jsonify({'message': 'OK'})
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Accept')
        response.headers.add('Access-Control-Allow-Methods', 'POST,OPTIONS')
        return response
    
    try:
        if 'images' not in request.files:
            return jsonify({'error': 'No images uploaded'}), 400
        
        files = request.files.getlist('images')
        if len(files) == 0:
            return jsonify({'error': 'No files selected'}), 400
        
        uploaded_filenames = []
        for file in files:
            if file and file.filename:
                if not allowed_file(file.filename):
                    continue
                original_name = secure_filename(file.filename)
                unique_name = f"{uuid.uuid4().hex}_{original_name}"
                filepath = os.path.join(UPLOAD_FOLDER, unique_name)
                file.save(filepath)
                uploaded_filenames.append(unique_name)
        
        if not uploaded_filenames:
            return jsonify({'error': 'No valid images uploaded'}), 400
        
        return jsonify({'filenames': uploaded_filenames}), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(UPLOAD_FOLDER, filename)

@app.route('/ping', methods=['GET'])
def ping():
    return jsonify({'status': 'OK', 'message': 'Server is running'})

if __name__ == '__main__':
    print("=" * 50)
    print("🚀 SERVER IS RUNNING!")
    print("=" * 50)
    print("📍 Local access:    http://localhost:8000")
    print("📍 Network access:   http://10.105.229.79:8000")
    print("=" * 50)
    print("🔑 Admin Password: Hamid1390")
    print("=" * 50)
    print("✅ ALL DATA IS SAVED PERMANENTLY!")
    print("   - Projects ✅ (projects.json)")
    print("   - Contact Info ✅ (contact.json)")
    print("   - Password ✅ (password.json)")
    print("   - Images ✅ (uploads/)")
    print("=" * 50)
    
    app.run(host='0.0.0.0', port=8000, debug=True)