from flask import Flask, request, jsonify
import requests
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = Flask(__name__)

# Hugging Face API configuration
HF_TOKEN = os.getenv('HF_TOKEN')
HF_API_URL = 'https://router.huggingface.co/v1/chat/completions'
MODEL_NAME = 'google/gemma-3-12b-it:featherless-ai'

@app.route('/')
def home():
    return jsonify({
        "message": "Welcome to Plutus AI Service",
        "usage": "POST /chat with {\"message\": \"your_message\", \"image_url\": \"optional_image_url\"}",
        "model": MODEL_NAME
    })

@app.route('/chat', methods=['POST'])
def chat():
    """
    Chat endpoint that forwards requests to Hugging Face API
    
    Request body:
    {
        "message": "your text message",
        "image_url": "optional image URL for vision models"
    }
    """
    try:
        # Get data from request
        data = request.get_json()
        if not data or 'message' not in data:
            return jsonify({'error': 'Message is required'}), 400

        user_message = data['message']
        image_url = data.get('image_url', None)

        # Build the content for the API call
        if image_url:
            # If image URL is provided, use vision format
            content = [
                {
                    "type": "text",
                    "text": user_message
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": image_url
                    }
                }
            ]
        else:
            # Text-only format
            content = user_message

        # Prepare the request to Hugging Face
        hf_payload = {
            "model": MODEL_NAME,
            "messages": [
                {
                    "role": "user",
                    "content": content
                }
            ],
            "stream": False,
            "max_tokens": 1000
        }

        # Make API call to Hugging Face
        response = requests.post(
            HF_API_URL,
            headers={
                'Authorization': f'Bearer {HF_TOKEN}',
                'Content-Type': 'application/json'
            },
            json=hf_payload,
            timeout=30
        )

        if response.status_code == 200:
            result = response.json()

            # Extract the AI response
            ai_response = result['choices'][0]['message']['content']
            finish_reason = result['choices'][0]['finish_reason']
            
            # Extract token usage info
            token_usage = result.get('usage', {})
            
            return jsonify({
                'response': ai_response,
                'finish_reason': finish_reason,
                'model': result.get('model', MODEL_NAME),
                'usage': {
                    'prompt_tokens': token_usage.get('prompt_tokens', 0),
                    'completion_tokens': token_usage.get('completion_tokens', 0),
                    'total_tokens': token_usage.get('total_tokens', 0)
                }
            })

        elif response.status_code == 401:
            return jsonify({'error': 'Invalid API token'}), 401
        elif response.status_code == 429:
            return jsonify({'error': 'Rate limit exceeded'}), 429
        else:
            return jsonify({
                'error': 'Hugging Face API error',
                'status_code': response.status_code,
                'details': response.text
            }), 503

    except requests.exceptions.Timeout:
        return jsonify({'error': 'Request timeout - API took too long to respond'}), 504
    except requests.exceptions.RequestException as e:
        return jsonify({'error': f'Network error: {str(e)}'}), 503
    except KeyError as e:
        return jsonify({'error': f'Invalid response format: {str(e)}'}), 500
    except Exception as e:
        return jsonify({'error': f'Server error: {str(e)}'}), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'service': 'plutus-ai-service',
        'model': MODEL_NAME
    })

if __name__ == '__main__':
    if not HF_TOKEN or HF_TOKEN == 'your_token_here':
        print("Warning: HF_TOKEN not found in environment variables")
        print("Please create a .env file with your Hugging Face API token")
        print("Example: HF_TOKEN=hf_your_actual_token")

    print(f"Starting Plutus AI Service on http://0.0.0.0:8000")
    print(f"Using model: {MODEL_NAME}")
    app.run(debug=True, port=8000, host='0.0.0.0')
