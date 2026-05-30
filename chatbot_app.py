import gradio as gr
import httpx
import json
import os

# Configuration
API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8787")
API_KEY = os.environ.get("API_KEY", "sk-duck-ai")
DEFAULT_MODEL = os.environ.get("DEFAULT_MODEL", "claude-haiku-4-5")

def get_available_models():
    """Fetch available models from the API."""
    try:
        response = httpx.get(
            f"{API_BASE_URL}/v1/models",
            headers={"Authorization": f"Bearer {API_KEY}"},
            timeout=10.0
        )
        if response.status_code == 200:
            data = response.json()
            return [model["id"] for model in data.get("data", [])]
    except Exception as e:
        print(f"Error fetching models: {e}")
    return [DEFAULT_MODEL]

def chat_with_api(message, history, model, web_search, system_prompt):
    """Send message to the API and stream the response."""
    messages = []
    
    # Add system prompt if provided
    if system_prompt:
        messages.append({"role": "system", "content": system_prompt})
    
    # Add conversation history
    for user_msg, assistant_msg in history:
        messages.append({"role": "user", "content": user_msg})
        messages.append({"role": "assistant", "content": assistant_msg})
    
    # Add current message
    messages.append({"role": "user", "content": message})
    
    try:
        response = httpx.post(
            f"{API_BASE_URL}/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {API_KEY}",
                "Content-Type": "application/json"
            },
            json={
                "model": model,
                "messages": messages,
                "stream": True,
                "web_search": web_search
            },
            timeout=120.0,
            stream=True
        )
        
        full_response = ""
        for line in response.iter_lines():
            if line.startswith("data: "):
                data = line[6:]
                if data == "[DONE]":
                    break
                try:
                    chunk = json.loads(data)
                    choices = chunk.get("choices", [])
                    if choices:
                        delta = choices[0].get("delta", {})
                        content = delta.get("content", "")
                        if content:
                            full_response += content
                            yield full_response
                except json.JSONDecodeError:
                    continue
                    
    except Exception as e:
        error_msg = f"Error: {str(e)}"
        yield error_msg

def create_chatbot_ui():
    """Create the Gradio chatbot interface."""
    
    # Get available models
    models = get_available_models()
    
    with gr.Blocks(title="Duck.ai Chatbot", theme=gr.themes.Soft()) as demo:
        gr.Markdown("# 🦆 Duck.ai Chatbot")
        gr.Markdown("Chat with AI using the Duck.ai API proxy")
        
        with gr.Row():
            with gr.Column(scale=4):
                chatbot = gr.Chatbot(
                    label="Chat",
                    height=500,
                    show_copy_button=True,
                    bubble_full_width=False,
                )
                
                with gr.Row():
                    msg_input = gr.Textbox(
                        label="Message",
                        placeholder="Type your message here...",
                        lines=2,
                        scale=4,
                        container=False,
                    )
                    send_btn = gr.Button("Send", variant="primary", scale=1)
                
                clear_btn = gr.Button("🗑️ Clear Conversation", size="sm")
            
            with gr.Column(scale=1):
                model_dropdown = gr.Dropdown(
                    choices=models,
                    value=DEFAULT_MODEL,
                    label="Model",
                    interactive=True
                )
                
                web_search_checkbox = gr.Checkbox(
                    label="Enable Web Search",
                    value=True,
                    interactive=True
                )
                
                system_prompt_input = gr.Textbox(
                    label="System Prompt (Optional)",
                    placeholder="You are a helpful assistant...",
                    lines=3,
                    interactive=True
                )
                
                gr.Markdown("---")
                gr.Markdown("**Settings:**")
                gr.Markdown(f"- API URL: `{API_BASE_URL}`")
                gr.Markdown(f"- Current Model: `{DEFAULT_MODEL}`")
        
        # State to store conversation history
        history_state = gr.State([])
        
        def user_message(user_message, history):
            """Handle user message input."""
            if not user_message:
                return "", history
            history = history + [[user_message, None]]
            return "", history
        
        def bot_response(history, model, web_search, system_prompt):
            """Generate bot response."""
            if not history:
                return history
            
            user_msg = history[-1][0]
            
            # Get previous history (excluding last incomplete turn)
            prev_history = [(h[0], h[1]) for h in history[:-1] if h[1] is not None]
            
            response_generator = chat_with_api(
                user_msg, 
                prev_history, 
                model, 
                web_search, 
                system_prompt
            )
            
            partial_response = ""
            for response in response_generator:
                history[-1][1] = response
                yield history
        
        def clear_conversation():
            """Clear the conversation history."""
            return []
        
        # Event handlers
        msg_input.submit(
            user_message,
            inputs=[msg_input, history_state],
            outputs=[msg_input, history_state]
        ).then(
            bot_response,
            inputs=[history_state, model_dropdown, web_search_checkbox, system_prompt_input],
            outputs=[chatbot]
        )
        
        send_btn.click(
            user_message,
            inputs=[msg_input, history_state],
            outputs=[msg_input, history_state]
        ).then(
            bot_response,
            inputs=[history_state, model_dropdown, web_search_checkbox, system_prompt_input],
            outputs=[chatbot]
        )
        
        clear_btn.click(
            clear_conversation,
            outputs=[history_state]
        ).then(
            lambda: None,
            outputs=[chatbot]
        )
    
    return demo

if __name__ == "__main__":
    demo = create_chatbot_ui()
    demo.launch(server_name="0.0.0.0", server_port=7860)
