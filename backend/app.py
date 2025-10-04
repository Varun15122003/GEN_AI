# from flask import Flask, request, jsonify
# from flask_cors import CORS
# import requests
# from deepface import DeepFace

# app = Flask(__name__)
# CORS(app)  # allow frontend to call backend

# # RapidAPI credentials
# API_URL = "https://ai-text-to-image-generator-api.p.rapidapi.com/realistic"
# API_HEADERS = {
#     "Content-Type": "application/json",
#     "x-rapidapi-host": "ai-text-to-image-generator-api.p.rapidapi.com",
#     "x-rapidapi-key": "6ea8d8ec8bmsh8c0a401f12f4465p146b28jsnd818f9b9a3e5"
# }

# # Map emotions → prompts
# PROMPT_MAP = {
#     "happy": "A joyful vibrant scene full of sunshine and flowers",
#     "sad": "A rainy dark street with a lonely person walking",
#     "angry": "A stormy sky with thunder and lightning",
#     "surprise": "A magical glowing treasure chest opening in the dark",
#     "fear": "A spooky haunted house with fog and shadows",
#     "neutral": "A calm peaceful landscape with mountains and lakes",
#     "disgust": "An abandoned messy room with broken furniture"
# }

# @app.route("/detect_emotion", methods=["POST"])
# def detect_emotion():
#     try:
#         # Save uploaded image
#         file = request.files["image"]
#         img_path = "temp.jpg"
#         file.save(img_path)

#         # Detect emotion with DeepFace
#         analysis = DeepFace.analyze(img_path=img_path, actions=['emotion'], enforce_detection=False)
#         dominant_emotion = analysis[0]['dominant_emotion']

#         # Pick prompt
#         prompt = PROMPT_MAP.get(dominant_emotion, "A peaceful landscape")

#         # Call Text-to-Image API
#         payload = {"inputs": prompt}
#         response = requests.post(API_URL, headers=API_HEADERS, json=payload)

#         print("API Response:", response.text)  # Debugging

#         if response.status_code == 200:
#             data = response.json()
#             # Adjust depending on API response format
#             if "image" in data:  
#                 image_data = data["image"]  # base64 string
#             elif "url" in data:  
#                 image_data = data["url"]   # image URL
#             else:
#                 return jsonify({"error": "Unknown API response format", "data": data}), 500

#             return jsonify({
#                 "emotion": dominant_emotion,
#                 "prompt": prompt,
#                 "image": image_data
#             })

#         else:
#             return jsonify({"error": "Image generation failed", "details": response.text}), 500

#     except Exception as e:
#         return jsonify({"error": str(e)}), 500


# if __name__ == "__main__":
#     print("🚀 Flask server starting on http://127.0.0.1:5000")
#     app.run(host="0.0.0.0", port=5000, debug=True)


import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from deepface import DeepFace
from huggingface_hub import InferenceClient
from io import BytesIO
import base64
from PIL import Image, ImageDraw

app = Flask(__name__)
CORS(app)

# ✅ HuggingFace Inference Client
client = InferenceClient(
    provider="fal-ai",
    api_key=os.environ.get("HF_TOKEN")  # may expire
)

# Emotion → Prompt mapping
PROMPT_MAP = {
    "happy": "A vibrant joyful scene with sunshine and flowers, ultra realistic",
    "sad": "A rainy dark street with a lonely person walking, moody photography",
    "angry": "A stormy sky with thunder and lightning, cinematic",
    "surprise": "A magical glowing treasure chest glowing in the dark, fantasy art",
    "fear": "A spooky haunted house with fog and shadows, cinematic",
    "neutral": "A calm peaceful landscape with mountains and lakes, photorealistic",
    "disgust": "An abandoned messy room with broken furniture, realistic"
}

def generate_dummy_image(text="Dummy Image"):
    """Create a simple dummy image with PIL"""
    img = Image.new("RGB", (512, 512), color=(200, 200, 200))
    draw = ImageDraw.Draw(img)
    draw.text((50, 250), text, fill=(0, 0, 0))
    return img


@app.route("/detect_emotion", methods=["POST"])
def detect_emotion():
    try:
        # Save uploaded image
        file = request.files["image"]
        img_path = "temp.jpg"
        file.save(img_path)

        # Detect emotion
        analysis = DeepFace.analyze(img_path=img_path, actions=['emotion'], enforce_detection=False)
        dominant_emotion = analysis[0]['dominant_emotion']

        # Select prompt
        prompt = PROMPT_MAP.get(dominant_emotion, "A peaceful landscape, realistic")

        try:
            # ✅ Try HuggingFace model
            image = client.text_to_image(
                prompt,
                model="tencent/HunyuanImage-3.0"
            )
        except Exception as api_err:
            print("⚠️ API failed, generating dummy image:", api_err)
            image = generate_dummy_image(f"{dominant_emotion.upper()} (Dummy)")

        # Convert to base64
        buffered = BytesIO()
        image.save(buffered, format="PNG")
        img_str = base64.b64encode(buffered.getvalue()).decode("utf-8")

        return jsonify({
            "emotion": dominant_emotion,
            "prompt": prompt,
            "image": f"data:image/png;base64,{img_str}"
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500



if __name__ == "__main__":
    print("🚀 Flask server running on http://127.0.0.1:5000")
    app.run(host="0.0.0.0", port=5000, debug=True)

