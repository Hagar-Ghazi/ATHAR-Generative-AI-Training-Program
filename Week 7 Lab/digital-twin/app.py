import gradio as gr

import config
from agent import OllamaError, check_ollama, run_agent
from tools import send_ntfy

LOCAL = config.APP_MODE == "local"
WELCOME = [{"role": "assistant", "content": "Hello, I'm Hagar's AI twin. Ask me about her education, experience or projects."}]
CSS = ".gradio-container{max-width:820px!important;margin:auto!important} h1{color:#0f5c63}"


def respond(text, shown, history, pending):
    text = (text or "").strip()
    if not text:
        yield "", shown, history, pending
        return
    shown = shown + [{"role": "user", "content": text[:1000]}]
    yield "", shown + [{"role": "assistant", "content": "Thinking…"}], history, pending
    try:
        answer, history, used = run_agent(text[:1000], history)
        for _, result in used:
            if result["status"] == "simulated":
                answer += "\n\n*Simulated: no real notification was sent.*"
            elif result["status"] == "pending_approval":
                pending = result["draft"]
                answer += "\n\n*Waiting for your approval below.*"
    except OllamaError as e:
        answer = str(e)
    except Exception:
        answer = "Something went wrong. Please try again."
    yield "", shown + [{"role": "assistant", "content": answer}], history, pending


def build():
    with gr.Blocks(title="Hagar's Digital Twin") as demo:
        gr.Markdown("# Hagar's Digital Twin\nAn AI assistant that answers from Hagar Ahmed Ghazi's professional profile. "
                    + ("**Local private mode.**" if LOCAL else "**Public demo: notifications are simulated.**"))
        history, pending = gr.State([]), gr.State("")
        bot = gr.Chatbot(value=WELCOME, height=420, label="Chat")
        box = gr.Textbox(placeholder="Ask about Hagar", label="Message", max_length=1000)
        with gr.Row():
            send = gr.Button("Send", variant="primary")
            clear = gr.Button("Clear conversation")
        gr.Examples(["What did Hagar study?", "Which projects has she built?",
                     "What hackathons has she won?", "What is Hagar's favorite movie?",
                     "Send Hagar a notification saying someone wants to contact her."], box)
        io = dict(fn=respond, inputs=[box, bot, history, pending],
                  outputs=[box, bot, history, pending], api_visibility="private")
        send.click(**io)
        box.submit(**io)
        clear.click(lambda: ("", WELCOME, [], ""), None, [box, bot, history, pending], api_visibility="private")

        if LOCAL:  # approval controls do not exist at all in public mode
            with gr.Group(visible=False) as panel:
                draft = gr.Textbox(label="Notification awaiting your approval", interactive=False)
                with gr.Row():
                    yes = gr.Button("Approve and send", variant="primary")
                    no = gr.Button("Reject")
            pending.change(lambda p: (gr.update(visible=bool(p)), p), pending, [panel, draft], api_visibility="private")

            def approve(message):
                if message:
                    gr.Info(send_ntfy(message, config.APP_MODE))
                return ""

            yes.click(approve, pending, pending, api_visibility="private")
            no.click(lambda: "", None, pending, api_visibility="private")
    return demo


if __name__ == "__main__":
    try:
        check_ollama()
    except OllamaError as e:
        raise SystemExit(str(e))
    print(f"Mode: {config.APP_MODE}")
    build().queue(max_size=20).launch(share=not LOCAL, server_name="127.0.0.1",
                                      theme=gr.themes.Soft(primary_hue="teal"), css=CSS)
