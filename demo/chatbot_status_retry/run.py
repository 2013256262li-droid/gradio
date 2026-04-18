import time
import random
import gradio as gr


def get_message_text(message_dict: dict) -> str:
    """Extract text content from a message dictionary, handling both formats."""
    content = message_dict.get("content", "")
    if isinstance(content, str):
        return content
    elif isinstance(content, list):
        text_parts = []
        for item in content:
            if isinstance(item, dict) and item.get("type") == "text":
                text_parts.append(item.get("text", ""))
        return "".join(text_parts)
    return str(content)


def respond_with_status(
    message: str,
    history: list[dict],
    should_fail: bool = False,
    delay: float = 1.0,
):
    """
    A chat function that demonstrates:
    1. Normal state transitions (pending -> generating -> complete)
    2. Error handling with retry option
    3. Delayed responses to show state transitions
    """
    if not history:
        history = []
    
    history.append({
        "role": "user",
        "content": [{"type": "text", "text": message}]
    })
    
    yield history
    
    time.sleep(delay)
    
    if should_fail:
        yield history + [{
            "role": "assistant",
            "content": [{"type": "text", "text": "Processing..."}],
            "metadata": {"status": "pending"}
        }]
        time.sleep(0.5)
        
        raise Exception("Network error: Failed to connect to API. Please try again.")
    
    response = {
        "role": "assistant",
        "content": [{"type": "text", "text": ""}]
    }
    
    for char in f"Echo: {message} ":
        response["content"][0]["text"] += char
        yield history + [response]
        time.sleep(0.05)
    
    additional_text = f"\n\nThis response was generated after {delay} seconds of 'processing'.\n"
    additional_text += "You can see the state transitions:\n"
    additional_text += "- Pending: Waiting for response\n"
    additional_text += "- Generating: Response is being generated\n"
    additional_text += "- Complete: Response finished\n"
    
    for char in additional_text:
        response["content"][0]["text"] += char
        yield history + [response]
        time.sleep(0.03)


def handle_undo(history, undo_data: gr.UndoData):
    """Handle undo action - restore the last user message to the textbox"""
    if not history:
        return [], ""
    
    index = undo_data.index
    if isinstance(index, (list, tuple)):
        index = index[0]
    
    last_user_msg = history[index]
    text = get_message_text(last_user_msg)
    
    return history[:index], text


def handle_retry(history, retry_data: gr.RetryData):
    """Handle retry action - retry the last failed message"""
    if not history:
        return history
    
    index = retry_data.index
    if isinstance(index, (list, tuple)):
        index = index[0]
    
    new_history = history[:index]
    previous_prompt = get_message_text(history[index])
    yield from respond_with_status(previous_prompt, new_history, should_fail=False, delay=1.5)


def handle_like(data: gr.LikeData):
    """Handle like/dislike feedback"""
    if data.liked:
        print("👍 You upvoted this response:", data.value)
    else:
        print("👎 You downvoted this response:", data.value)


with gr.Blocks(title="Chat Status & Retry Demo") as demo:
    gr.Markdown("""
    # 🤖 Chatbot Status Transitions & Retry Demo
    
    This demo shows:
    1. **Normal flow**: Pending → Generating → Complete
    2. **Error handling**: When a message fails, a retry button appears
    3. **Undo functionality**: Undo the last message and try again
    4. **Like/Dislike**: Provide feedback on responses
    
    ## How to use:
    - Type a message and click "Send" to see normal flow
    - Check "Simulate failure" to test error handling
    - Adjust "Processing delay" to see state transitions more clearly
    """)
    
    with gr.Row():
        with gr.Column(scale=3):
            chatbot = gr.Chatbot(
                label="Chat",
                type="messages",
                avatar_images=(
                    None,
                    "https://em-content.zobj.net/source/twitter/376/robot_1f916.png",
                ),
                height=500,
            )
            msg = gr.Textbox(
                label="Your Message",
                placeholder="Type a message here...",
                lines=1,
            )
            
            with gr.Row():
                submit_btn = gr.Button("Send", variant="primary")
                clear_btn = gr.Button("Clear")
        
        with gr.Column(scale=1):
            gr.Markdown("### Settings")
            should_fail = gr.Checkbox(
                label="Simulate failure",
                value=False,
                info="Check this to make the next message fail"
            )
            delay = gr.Slider(
                label="Processing delay (seconds)",
                minimum=0.5,
                maximum=5.0,
                value=1.5,
                step=0.5,
                info="Adjust to see state transitions"
            )
            
            gr.Markdown("""
            ### State Explanation:
            - 🟡 **Pending**: Message sent, waiting for response
            - 🟢 **Generating**: Response is being generated (streaming)
            - ✅ **Complete**: Response finished
            - ❌ **Error**: Something went wrong - click Retry
            """)
    
    gr.Markdown("""
    ### Example messages to try:
    1. "Hello, how are you?" (normal flow)
    2. "What's the weather today?" (with simulated failure)
    3. "Tell me a joke" (then click Undo to try again)
    """)

    submit_event = submit_btn.click(
        respond_with_status,
        [msg, chatbot, should_fail, delay],
        [chatbot]
    )
    submit_event.then(lambda: "", None, [msg])
    
    msg.submit(
        respond_with_status,
        [msg, chatbot, should_fail, delay],
        [chatbot]
    ).then(lambda: "", None, [msg])

    chatbot.undo(handle_undo, chatbot, [chatbot, msg])
    chatbot.retry(handle_retry, chatbot, [chatbot])
    chatbot.like(handle_like, None, None)
    
    clear_btn.click(lambda: ([], ""), None, [chatbot, msg])


if __name__ == "__main__":
    demo.launch()
