import gradio as gr

from assistant import TechMartAssistant
from config import Settings


class ChatApp:
    TITLE = "🛒 TechMart Assistant"
    DESCRIPTION = "Answers from TechMart's documents, with sources. All data is fictional."
    EXAMPLES = [
        "How do I pair my earbuds?",
        "How many days of annual leave do I get?",
        "Is delivery free for 3,000 rupees?",
    ]

    def __init__(self, assistant: TechMartAssistant, password: str = ""):
        self.assistant = assistant
        self.password = password

    def respond(self, message, history):
        if not message.strip():
            return "Please type a question."
        try:
            answer = self.assistant.ask(message)
        except Exception as error:
            print(f"[error] {type(error).__name__}: {error}", flush=True)
            return "Sorry, something went wrong. Please try again in a minute."
        if not answer.is_known:
            return answer.text
        return f"{answer.text}\n\n**Searched:** {'; '.join(answer.sources)}"

    def warm_up(self):
        try:
            self.assistant.knowledge_base.build()
        except Exception as error:
            print(f"[startup] {type(error).__name__}: {error}", flush=True)

    def build(self):
        return gr.ChatInterface(
            self.respond,
            title=self.TITLE,
            description=self.DESCRIPTION,
            examples=self.EXAMPLES,
            cache_examples=False,
        )

    def launch(self):
        self.warm_up()
        self.build().launch(auth=("student", self.password) if self.password else None)


if __name__ == "__main__":
    settings = Settings()
    ChatApp(TechMartAssistant.from_settings(settings), settings.app_password).launch()
