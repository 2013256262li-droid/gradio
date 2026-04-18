import time
import gradio as gr


def slow_echo(message, history):
    """
    A slow echo function that demonstrates:
    - State transitions (pending -> generating -> complete)
    - Optional failure mode
    - Streaming response
    """
    for i in range(len(message)):
        time.sleep(0.05)
        yield "You typed: " + message[: i + 1]
    
    additional_text = f"\n\nThis is a {len(message)}-character message.\n"
    additional_text += "The response was streamed character by character.\n"
    additional_text += "You can see the state transitions in the chatbot component."
    
    for char in additional_text:
        time.sleep(0.03)
        yield message[:] + char


def create_chatinterface_demo():
    """
    Create a ChatInterface demo showing:
    1. Normal state transitions
    2. Retry functionality
    3. Undo functionality
    4. Like/Dislike feedback
    """
    with gr.Blocks(title="ChatInterface Status Demo") as demo:
        gr.Markdown("""
        # 🤖 ChatInterface Status & Retry Demo
        
        This demo uses **ChatInterface** (Gradio's high-level chat abstraction) and shows:
        - Automatic state management
        - Built-in retry and undo buttons
        - Like/dislike feedback
        - Streaming responses
        
        ## Features:
        - 🟡 **Pending**: Message sent, waiting for response
        - 🟢 **Generating**: Response is being streamed
        - ✅ **Complete**: Response finished
        - 🔄 **Retry**: Click to retry the last message
        - ↩️ **Undo**: Click to undo and edit your message
        """)
        
        chatbot = gr.ChatInterface(
            fn=slow_echo,
            title="Slow Echo Chat",
            description="Type a message and watch it stream back character by character.",
            theme="soft",
            examples=[
                "Hello, how are you?",
                "Tell me a short story",
                "What is the meaning of life?",
            ],
            cache_examples=False,
            retry_btn="🔄 Retry",
            undo_btn="↩️ Undo",
            clear_btn="🗑️ Clear",
            submit_btn="➤ Send",
            stop_btn="⏹️ Stop",
        )
        
        gr.Markdown("""
        ### How to use:
        1. Type a message and press Enter or click "Send"
        2. Watch the response stream character by character
        3. Click "🔄 Retry" to resend the last message
        4. Click "↩️ Undo" to remove the last exchange and edit your message
        5. Click "🗑️ Clear" to start fresh
        
        ### State transitions you'll see:
        - **Pending dots** (bot avatar with loading animation): Message sent, waiting for first response
        - **Generating state**: Response is actively being streamed
        - **Complete**: Response finished, no more activity
        """)
    
    return demo


demo = create_chatinterface_demo()


if __name__ == "__main__":
    demo.launch()
