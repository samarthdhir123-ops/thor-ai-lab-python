
import ast
import json
import math
import operator
from pathlib import Path

import pyttsx3


# ==========================================
# THOR AI ASSISTANT v2.3
# VOICE + PERSISTENT MEMORY + CALCULATOR
# ==========================================

MEMORY_FILE = Path(__file__).with_name("thor_memory.json")


# ==========================================
# VOICE ENGINE
# Fresh engine for every response
# ==========================================

def reply(message):
    print(f"\nTHOR: {message}", flush=True)

    speaker = None

    try:
        speaker = pyttsx3.init("sapi5")
        speaker.setProperty("rate", 160)
        speaker.setProperty("volume", 1.0)

        speaker.say(str(message))
        speaker.runAndWait()

    except Exception as error:
        print(
            "Voice output unavailable:",
            type(error).__name__,
            str(error)
        )

    finally:
        if speaker is not None:
            try:
                speaker.stop()
            except Exception:
                pass


# ==========================================
# PERSISTENT MEMORY
# ==========================================

def load_memory():

    if not MEMORY_FILE.exists():
        return []

    try:
        data = json.loads(
            MEMORY_FILE.read_text(encoding="utf-8")
        )

        if isinstance(data, list) and all(
            isinstance(item, str) for item in data
        ):
            return data

        print("THOR: Invalid memory format. Starting empty.")

    except (OSError, json.JSONDecodeError):
        print("THOR: Could not read memory file.")

    return []


def save_memory(memory):

    temp_file = MEMORY_FILE.with_suffix(".tmp")

    try:
        temp_file.write_text(
            json.dumps(
                memory,
                indent=4,
                ensure_ascii=False
            ),
            encoding="utf-8"
        )

        temp_file.replace(MEMORY_FILE)
        return True

    except OSError as error:
        print("Memory save error:", error)
        return False


# ==========================================
# SAFE CALCULATOR
# ==========================================

ALLOWED_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}


def calculate(expression):

    if len(expression) > 120:
        raise ValueError("Expression is too long.")

    tree = ast.parse(expression, mode="eval")

    if sum(1 for _ in ast.walk(tree)) > 30:
        raise ValueError("Expression is too complex.")

    def evaluate(node):

        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):

            if type(node.value) not in (int, float):
                raise ValueError("Only numbers are allowed.")

            return node.value

        if isinstance(node, ast.UnaryOp):

            if isinstance(node.op, ast.UAdd):
                return evaluate(node.operand)

            if isinstance(node.op, ast.USub):
                return -evaluate(node.operand)

            raise ValueError("Operation not allowed.")

        if isinstance(node, ast.BinOp):

            operation = ALLOWED_OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Operation not allowed.")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Power limit is 10.")

            result = operation(left, right)

            if isinstance(result, int):
                if result.bit_length() > 333:
                    raise ValueError("Result is too large.")

            if isinstance(result, float):
                if not math.isfinite(result) or abs(result) > 1e100:
                    raise ValueError("Result is too large.")

            return result

        raise ValueError("Invalid expression.")

    return evaluate(tree)


# ==========================================
# INITIALIZE DATA
# ==========================================

memory = load_memory()
conversation_history = []


# ==========================================
# START THOR
# ==========================================

print("=" * 46)
print("       THOR AI ASSISTANT v2.3")
print("       VOICE + MEMORY + CALCULATOR")
print("=" * 46)

reply(
    f"Hello boss! I am Thor. "
    f"I loaded {len(memory)} saved memories."
)

print("\nType 'help' to see commands.")
print("Type 'exit' to close Thor.")


# ==========================================
# MAIN ASSISTANT LOOP
# ==========================================

while True:

    try:
        question = input("\nYou: ").strip()

    except (EOFError, KeyboardInterrupt):
        print()
        reply("Goodbye boss. Your memories are saved.")
        break

    command = question.lower()

    if not question:
        continue

    # EXIT
    if command in ("exit", "quit"):
        reply("See you next time, boss!")
        break

    # HELP
    if command == "help":

        print("""
THOR COMMANDS:

remember: <something>
    Save information permanently.

what do you remember?
    Display saved memories.

forget: <number>
    Delete one saved memory.

forget memory
    Delete all saved memories.

show history
    Display recent conversation.

calculate: <expression>
    Calculate a mathematical expression.

hello
    Greet Thor.

exit
    Close Thor.
""")
        continue

    # SAVE MEMORY
    if command.startswith("remember:"):

        fact = question[len("remember:"):].strip()

        if not fact:
            reply("Tell me what you want me to remember.")

        elif fact in memory:
            reply("I already remember that.")

        else:
            memory.append(fact)

            if save_memory(memory):
                reply("Memory saved permanently.")
            else:
                memory.pop()
                reply("I could not save that memory.")

        continue

    
    # RECALL MEMORY
    if command in (
        "what do you remember?",
        "what do you remember",
        "show memory"
    ):

        if memory:
            print("\nTHOR remembers:")

            for number, fact in enumerate(memory, start=1):
                print(f"{number}. {fact}")

            # Speak all saved memories aloud
            spoken_memories = " ".join(
                f"Memory {number}: {fact.rstrip(' .!?')}."
                for number, fact in enumerate(memory, start=1)
            )

            reply("Here is everything I remember. " + spoken_memories)

        else:
            reply("I haven't saved any memories yet.")

        continue


    # DELETE ONE MEMORY
    if command.startswith("forget:"):

        try:
            number = int(
                question[len("forget:"):].strip()
            )

            if 1 <= number <= len(memory):

                removed = memory.pop(number - 1)

                if save_memory(memory):
                    reply(f"Memory {number} deleted.")

                else:
                    memory.insert(number - 1, removed)
                    reply("I could not update the memory file.")

            else:
                reply("Memory number not found.")

        except ValueError:
            reply("Please provide a valid memory number.")

        continue

    # DELETE ALL MEMORY
    if command == "forget memory":

        old_memory = memory.copy()
        memory.clear()

        if save_memory(memory):
            reply("All saved memories have been cleared.")

        else:
            memory.extend(old_memory)
            reply("I could not update the memory file.")

        continue

    # CONVERSATION HISTORY
    if command in (
        "show history",
        "show conversation"
    ):

        if conversation_history:

            print("\nRecent conversation:")

            for item in conversation_history[-10:]:
                print("-", item)

            reply("Your recent conversation is displayed above.")

        else:
            reply("There is no conversation history yet.")

        continue

    # CALCULATOR
    if command.startswith("calculate:"):

        expression = question[len("calculate:"):].strip()

        try:
            result = calculate(expression)

            message = f"The answer is {result}."

            conversation_history.append(
                f"{expression} = {result}"
            )

            reply(message)

        except (
            ValueError,
            SyntaxError,
            TypeError,
            ZeroDivisionError,
            OverflowError
        ):
            reply(
                "I could not calculate that expression. "
                "Please check it."
            )

        continue

    # LIMIT HISTORY
    conversation_history.append(question)

    if len(conversation_history) > 20:
        conversation_history.pop(0)

    # BASIC RESPONSES
    if "who are you" in command:

        reply(
            "I am your personal Thor AI Lab assistant."
        )

    elif "hello" in command or command == "hi":

        reply("Hey boss! What are we building today?")

    elif "thank you" in command or command == "thanks":

        reply("You're welcome, boss!")

    else:

        reply(
            "I heard you. My offline version supports "
            "persistent memory and calculations."
        )
