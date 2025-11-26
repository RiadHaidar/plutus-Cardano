import grpc
from concurrent import futures
import requests
import os
from dotenv import load_dotenv
import plutus_pb2
import plutus_pb2_grpc

# Load environment variables
load_dotenv()

# Hugging Face API configuration
HF_TOKEN = os.getenv('HF_TOKEN')
HF_API_URL = 'https://router.huggingface.co/v1/chat/completions'
MODEL_NAME = 'google/gemma-3-12b-it:featherless-ai'


class PlutusServiceServicer(plutus_pb2_grpc.PlutusServiceServicer):
    """Implementation of PlutusService gRPC service"""

    def Chat(self, request, context):
        """
        Handle chat requests with optional image support
        """
        try:
            # Validate request
            if not request.message:
                context.set_code(grpc.StatusCode.INVALID_ARGUMENT)
                context.set_details('Message is required')
                return plutus_pb2.ChatResponse()

            user_message = request.message
            image_url = request.image_url if request.image_url else None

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

                # Create protobuf response
                chat_response = plutus_pb2.ChatResponse()
                chat_response.response = ai_response
                chat_response.finish_reason = finish_reason
                chat_response.model = result.get('model', MODEL_NAME)

                # Set token usage
                chat_response.usage.prompt_tokens = token_usage.get('prompt_tokens', 0)
                chat_response.usage.completion_tokens = token_usage.get('completion_tokens', 0)
                chat_response.usage.total_tokens = token_usage.get('total_tokens', 0)

                return chat_response

            elif response.status_code == 401:
                context.set_code(grpc.StatusCode.UNAUTHENTICATED)
                context.set_details('Invalid API token')
                return plutus_pb2.ChatResponse()

            elif response.status_code == 429:
                context.set_code(grpc.StatusCode.RESOURCE_EXHAUSTED)
                context.set_details('Rate limit exceeded')
                return plutus_pb2.ChatResponse()

            else:
                context.set_code(grpc.StatusCode.UNAVAILABLE)
                context.set_details(f'Hugging Face API error: {response.status_code}')
                return plutus_pb2.ChatResponse()

        except requests.exceptions.Timeout:
            context.set_code(grpc.StatusCode.DEADLINE_EXCEEDED)
            context.set_details('Request timeout - API took too long to respond')
            return plutus_pb2.ChatResponse()

        except requests.exceptions.RequestException as e:
            context.set_code(grpc.StatusCode.UNAVAILABLE)
            context.set_details(f'Network error: {str(e)}')
            return plutus_pb2.ChatResponse()

        except KeyError as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f'Invalid response format: {str(e)}')
            return plutus_pb2.ChatResponse()

        except Exception as e:
            context.set_code(grpc.StatusCode.INTERNAL)
            context.set_details(f'Server error: {str(e)}')
            return plutus_pb2.ChatResponse()

    def HealthCheck(self, request, context):
        """
        Health check endpoint
        """
        health_response = plutus_pb2.HealthResponse()
        health_response.status = 'healthy'
        health_response.service = 'plutus-ai-service'
        health_response.model = MODEL_NAME

        return health_response


def serve():
    """Start the gRPC server"""
    # Create server with thread pool
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))

    # Add servicer to server
    plutus_pb2_grpc.add_PlutusServiceServicer_to_server(
        PlutusServiceServicer(), server)

    # Listen on port 50051
    listen_addr = '[::]:50051'
    server.add_insecure_port(listen_addr)

    print("=" * 60)
    print("PLUTUS AI SERVICE - gRPC SERVER")
    print("=" * 60)
    print(f"Server listening on: {listen_addr}")
    print(f"Using model: {MODEL_NAME}")
    print(f"Protocol: gRPC/HTTP2 with Protocol Buffers")
    print("=" * 60)

    if not HF_TOKEN or HF_TOKEN == 'your_token_here':
        print("\nWarning: HF_TOKEN not found in environment variables")
        print("Please create a .env file with your Hugging Face API token")
        print("Example: HF_TOKEN=hf_your_actual_token\n")

    server.start()
    print("\nServer started successfully! Press Ctrl+C to stop.\n")
    server.wait_for_termination()


if __name__ == '__main__':
    serve()
