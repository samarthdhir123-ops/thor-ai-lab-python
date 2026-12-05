print("=" * 42)
print("       THOR AI LAB — OFFLINE MODE")
print("=" * 42)
print("Thor is ready. Type 'exit' to close.")

while True:
    question = input("\nYou: ").strip()

    if question.lower() in ["exit", "quit"]:
        print("THOR: See you next time, boss!")
        break

    elif not question:
        print("THOR: Ask me something, boss!")

    elif "who are you" in question.lower():
        print("THOR: I'm your Thor AI Lab assistant prototype.")
        print("I'm currently running in offline demo mode.")

    else:
        print("THOR: My offline prototype is running!")
        print("Live AI responses will be enabled when API access is available.")