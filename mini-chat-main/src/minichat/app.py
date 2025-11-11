from minichat.model.chat_session import ChatSession
from minichat.model.backend_factory import BackendFactory
from minichat.controller.chat_controller import ChatController
from minichat.model.role import Role

def _last_assistant_text(session: ChatSession) -> str | None:
    for m in reversed(session.all()):
        if m.role == Role.ASSISTANT:
            return m.content
    return None

def main():
    session = ChatSession()
    backend = BackendFactory.create("DialoGPT-medium")
    controller = ChatController(session, backend)

    print("MiniChat console — type 'exit' to quit.")
    while True:
        msg = input("You: ").strip()
        if not msg:
            continue
        if msg.lower() in {"exit", "quit"}:
            break
        try:
            controller.send_user(msg)
        except Exception as e:
            print(f"[backend error] {e}")
            continue
        reply = _last_assistant_text(session) or "(no reply)"
        print("Bot:", reply)

if __name__ == "__main__":
    main()
