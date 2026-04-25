from flask import Flask
from api.routes import fusion_bp
from database.db_handler import init_db

app = Flask(__name__)

# Initialize database
init_db()

# Register API routes
app.register_blueprint(fusion_bp, url_prefix='/api')

if __name__ == '__main__':
    print("🐘 Gaja-Saviya Fusion Engine Starting...")
    print("📡 API running at http://localhost:5000")
    print("📋 Endpoints:")
    print("   GET  /api/health   → Check API status")
    print("   POST /api/fuse     → Submit sensor inputs")
    print("   GET  /api/results  → Get all results")
    print("   GET  /api/threats  → Get real threats only")
    app.run(debug=True, port=5000)