import os
from flask import Flask, request, jsonify

app = Flask(__name__)

# Base de données temporaire en mémoire
scores_db = []

@app.route('/login', methods=['POST'])
def login():
    return jsonify({"status": "ok"})

@app.route('/score', methods=['POST'])
def add_score():
    data = request.json
    if data and "username" in data and "score" in data:
        scores_db.append({"name": data["username"], "score": data["score"]})
        scores_db.sort(key=lambda x: x["score"], reverse=True)
        return jsonify({"status": "success"})
    return jsonify({"status": "error"}), 400

@app.route('/leaderboard', methods=['GET'])
def get_leaderboard():
    return jsonify(scores_db[:10])

if __name__ == '__main__':
    # Détection automatique du port d'écoute fourni par le serveur Web
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port)