from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from dotenv import load_dotenv
import google.generativeai as genai
import json
import os

load_dotenv()

app = Flask(__name__)
CORS(app)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("❌ GEMINI_API_KEY not set in environment variables")

genai.configure(api_key=GEMINI_API_KEY)

# ✅ Home route (VERY IMPORTANT)
@app.route("/")
def home():
    return render_template("index3.html")


# ✅ Itinerary API Route
@app.route("/generate-itinerary", methods=["POST"])
def generate_itinerary():
    try:
        data = request.get_json()

        if not data:
            return jsonify({"error": "No JSON received"}), 400

        destination = data.get("destination")
        budget = data.get("budget")
        days = data.get("days")
        interests = data.get("interests")

        if not all([destination, budget, days, interests]):
            return jsonify({"error": "Missing required fields"}), 400

        prompt = f"""
You are an AI travel planner tailored for students on a budget.

Create a {days}-day itinerary for {destination} with a {budget} budget.
Interests: {interests}.

Return ONLY a valid JSON object with this exact structure:

{{
  "destination": "{destination}",
  "itinerary": [
    {{
      "day": 1,
      "places": [
        {{
          "name": "Place Name",
          "description": "Short student-friendly description.",
          "estimated_cost": "Cost in local currency",
          "lat": 0.0,
          "lng": 0.0
        }}
      ]
    }}
  ]
}}
"""

        model = genai.GenerativeModel("gemini-2.5-flash")

        # ✅ Force JSON output
        response = model.generate_content(
            prompt,
            generation_config={
                "response_mime_type": "application/json"
            }
        )

        result_text = response.text.strip()

        # Parse JSON safely
        itinerary_json = json.loads(result_text)

        return jsonify(itinerary_json)

    except json.JSONDecodeError:
        return jsonify({"error": "AI returned invalid JSON"}), 500

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)