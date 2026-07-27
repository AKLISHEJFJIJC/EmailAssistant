from flask import Flask, request, jsonify
from flask_cors import CORS

from nlp_engine import analyze_text


app = Flask(__name__)

CORS(app)


@app.route("/")
def home():

    return jsonify({
        "message": "IntelliFlow backend is running successfully!"
    })


@app.route("/api/analyze", methods=["POST"])
def analyze():

    try:

        data = request.get_json()

        text = data.get("text", "").strip()

        if not text:

            return jsonify({
                "success": False,
                "message": "No text was provided."
            }), 400


        # ==========================================
        # RUN NLP PIPELINE
        # ==========================================

        result = analyze_text(text)


        # ==========================================
        # RETURN ANALYSIS
        # ==========================================

        return jsonify({

            "success": True,

            "message": "Email analyzed successfully.",

            "original_text": text,

            "subject": result["subject"],

            "summary": result["summary"],

            "action_items": result["action_items"],

            "deadlines": result["deadlines"],

            "people": result["people"],

            "intent": result["intent"],

            "reply": result["reply"]

        })


    except Exception as error:

        print("ERROR:", error)

        return jsonify({

            "success": False,

            "message": str(error)

        }), 500


if __name__ == "__main__":

    app.run(
        debug=True,
        port=5000
    )