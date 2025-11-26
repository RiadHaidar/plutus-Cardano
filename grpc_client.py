import grpc
import plutus_pb2
import plutus_pb2_grpc


def test_health_check():
    """Test the health check endpoint"""
    print("=" * 60)
    print("Testing Health Check...")
    print("=" * 60)

    with grpc.insecure_channel('localhost:50051') as channel:
        stub = plutus_pb2_grpc.PlutusServiceStub(channel)

        # Create empty health request
        request = plutus_pb2.HealthRequest()

        try:
            response = stub.HealthCheck(request)
            print(f"Status: {response.status}")
            print(f"Service: {response.service}")
            print(f"Model: {response.model}")
            print()
        except grpc.RpcError as e:
            print(f"gRPC Error: {e.code()}: {e.details()}")
            print()


def test_text_chat():
    """Test text-only chat"""
    print("=" * 60)
    print("Testing Text Chat...")
    print("=" * 60)

    with grpc.insecure_channel('localhost:50051') as channel:
        stub = plutus_pb2_grpc.PlutusServiceStub(channel)

        # Create chat request
        request = plutus_pb2.ChatRequest()
        request.message = "Hi! Please introduce yourself."

        try:
            response = stub.Chat(request)
            print(f"Response: {response.response}")
            print(f"Finish Reason: {response.finish_reason}")
            print(f"Model: {response.model}")
            print(f"Token Usage:")
            print(f"  - Prompt tokens: {response.usage.prompt_tokens}")
            print(f"  - Completion tokens: {response.usage.completion_tokens}")
            print(f"  - Total tokens: {response.usage.total_tokens}")
            print()
        except grpc.RpcError as e:
            print(f"gRPC Error: {e.code()}: {e.details()}")
            print()


def test_image_chat():
    """Test image + text chat (vision model)"""
    print("=" * 60)
    print("Testing Image + Text Chat...")
    print("=" * 60)

    with grpc.insecure_channel('localhost:50051') as channel:
        stub = plutus_pb2_grpc.PlutusServiceStub(channel)

        # Create chat request with image
        request = plutus_pb2.ChatRequest()
        request.message = "Describe this image in one sentence."
        request.image_url = "https://cdn.britannica.com/61/93061-050-99147DCE/Statue-of-Liberty-Island-New-York-Bay.jpg"

        try:
            response = stub.Chat(request)
            print(f"Response: {response.response}")
            print(f"Finish Reason: {response.finish_reason}")
            print(f"Model: {response.model}")
            print(f"Token Usage:")
            print(f"  - Prompt tokens: {response.usage.prompt_tokens}")
            print(f"  - Completion tokens: {response.usage.completion_tokens}")
            print(f"  - Total tokens: {response.usage.total_tokens}")
            print()
        except grpc.RpcError as e:
            print(f"gRPC Error: {e.code()}: {e.details()}")
            print()


def test_error_handling():
    """Test error handling with missing message"""
    print("=" * 60)
    print("Testing Error Handling (Empty Message)...")
    print("=" * 60)

    with grpc.insecure_channel('localhost:50051') as channel:
        stub = plutus_pb2_grpc.PlutusServiceStub(channel)

        # Create empty request
        request = plutus_pb2.ChatRequest()
        request.message = ""  # Empty message should trigger error

        try:
            response = stub.Chat(request)
            print(f"Response: {response.response}")
            print()
        except grpc.RpcError as e:
            print(f"Expected Error - gRPC Code: {e.code()}")
            print(f"Details: {e.details()}")
            print()


def interactive_chat():
    """Interactive chat session"""
    print("=" * 60)
    print("INTERACTIVE CHAT MODE")
    print("=" * 60)
    print("Type your messages below. Type 'quit' or 'exit' to stop.")
    print("Type 'image <url> <message>' to send an image.\n")

    with grpc.insecure_channel('localhost:50051') as channel:
        stub = plutus_pb2_grpc.PlutusServiceStub(channel)

        while True:
            try:
                user_input = input("You: ").strip()

                if user_input.lower() in ['quit', 'exit', 'q']:
                    print("Goodbye!")
                    break

                if not user_input:
                    continue

                # Create request
                request = plutus_pb2.ChatRequest()

                # Check if it's an image request
                if user_input.startswith('image '):
                    parts = user_input.split(' ', 2)
                    if len(parts) >= 3:
                        request.image_url = parts[1]
                        request.message = parts[2]
                    else:
                        print("Usage: image <url> <message>")
                        continue
                else:
                    request.message = user_input

                # Make gRPC call
                response = stub.Chat(request)
                print(f"\nAI: {response.response}")
                print(f"[Tokens: {response.usage.total_tokens}]\n")

            except grpc.RpcError as e:
                print(f"\nError: {e.code()}: {e.details()}\n")
            except KeyboardInterrupt:
                print("\nGoodbye!")
                break
            except Exception as e:
                print(f"\nUnexpected error: {str(e)}\n")


if __name__ == '__main__':
    print("\n" + "=" * 60)
    print("PLUTUS AI SERVICE - gRPC CLIENT TESTS")
    print("=" * 60 + "\n")

    try:
        # Run automated tests
        test_health_check()
        test_text_chat()
        test_image_chat()
        test_error_handling()

        print("=" * 60)
        print("ALL TESTS COMPLETED!")
        print("=" * 60 + "\n")

        # Ask if user wants interactive mode
        choice = input("Start interactive chat? (y/n): ").strip().lower()
        if choice == 'y':
            print()
            interactive_chat()

    except grpc.RpcError as e:
        if e.code() == grpc.StatusCode.UNAVAILABLE:
            print("ERROR: Could not connect to gRPC server")
            print("Make sure the gRPC server is running (python grpc_server.py)")
        else:
            print(f"gRPC Error: {e.code()}: {e.details()}")
    except Exception as e:
        print(f"ERROR: {str(e)}")
