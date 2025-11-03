from core.chatbot_engine import MLChatBot

print("🤖 ML ChatBot Boot v1.0 - Aprendendo e Evoluindo...")
bot = MLChatBot()

while True:
    try:
        user_input = input("\nVocê: ")
        if user_input.lower() in ["sair", "exit", "quit"]:
            print("👋 Até logo! O conhecimento foi salvo.")
            break

        response = bot.ask(user_input)
        print(f"Bot: {response}")

    except KeyboardInterrupt:
        print("\n👋 Encerrado.")
        break
    except Exception as e:
        print(f"Erro: {e}")