from flask import Flask, request, jsonify
from pymongo import MongoClient
from datetime import datetime
import os

app = Flask(__name__)

# MongoDB connection (NO AUTH for Part 1)
# client = MongoClient(
#     os.environ.get("MONGODB_URI", "mongodb://localhost:27017/")
# )

# db = client.flask_db
# collection = db.data

# For Part 2 with AUTH
# -------------------- MongoDB Config --------------------
# These values will be injected by Kubernetes (Secrets + ConfigMaps)
MONGO_USER = os.environ.get("MONGO_USER")
MONGO_PASSWORD = os.environ.get("MONGO_PASSWORD")
MONGO_HOST = os.environ.get("MONGO_HOST")
MONGO_DB = os.environ.get("MONGO_DB")

# Build MongoDB connection URI with authentication
MONGODB_URI = (
    f"mongodb://{MONGO_USER}:{MONGO_PASSWORD}"
    f"@{MONGO_HOST}:27017/{MONGO_DB}?authSource=admin"
)

# -------------------- MongoDB Client --------------------
client = MongoClient(MONGODB_URI)
db = client[MONGO_DB]
collection = db.data

@app.route("/")
def index():
    return f"Welcome to the Flask app! The current time is: {datetime.now()}"

@app.route("/data", methods=["GET", "POST"])
def data():
    if request.method == "POST":
        data = request.get_json()
        collection.insert_one(data)
        return jsonify({"status": "Data inserted"}), 201

    data = list(collection.find({}, {"_id": 0}))
    return jsonify(data), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
