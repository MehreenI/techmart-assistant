import streamlit as st

from assistant import TechMartAssistant
from config import Settings


@st.cache_resource(show_spinner="Reading TechMart's documents...")
def load_assistant():
    assistant = TechMartAssistant.from_settings(Settings())
    assistant.knowledge_base.build()
    return assistant


class ChatPage:
    TITLE = "TechMart Assistant"
    ERROR = "Sorry, something went wrong. Please try again in a minute."

    def __init__(self, load_assistant):
        self.load_assistant = load_assistant
        self.messages = st.session_state.setdefault("messages", [])

    def render(self):
        st.set_page_config(page_title=self.TITLE, page_icon="🛒")
        st.title(f"🛒 {self.TITLE}")
        st.caption("Answers from TechMart's documents, with sources. All data is fictional.")
        if st.sidebar.button("Clear chat"):
            self.messages.clear()
        for message in self.messages:
            self._show(message)
        if question := st.chat_input("Ask about returns, delivery, leave or earbuds"):
            self._add("user", question)
            with st.spinner("Searching the documents..."):
                text, sources = self._answer(question)
            self._add("assistant", text, sources)

    def _answer(self, question):
        try:
            answer = self.load_assistant().ask(question)
        except Exception as error:
            print(f"[error] {type(error).__name__}: {error}", flush=True)
            return self.ERROR, []
        return answer.text, answer.sources if answer.is_known else []

    def _add(self, role, text, sources=()):
        message = {"role": role, "text": text, "sources": sources}
        self.messages.append(message)
        self._show(message)

    @staticmethod
    def _show(message):
        with st.chat_message(message["role"]):
            st.write(message["text"])
            if message["sources"]:
                with st.expander("Searched sections"):
                    st.markdown("\n".join(f"- {source}" for source in message["sources"]))


ChatPage(load_assistant).render()
