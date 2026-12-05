
import ast
import json
import math
import operator
from pathlib import Path

# Persistent memory stored locally beside this script
MEMORY_FILE = Path(__file__).with_name("thor_memory.json")

OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}


def load_memory():
    if not MEMORY_FILE.exists():
        return []

    try:
        data = json.loads(MEMORY_FILE.read_text(encoding="utf-8"))
        if isinstance(data, list) and all(isinstance(x, str) for x in data):
            return data
        print("THOR: Memory file has an unexpected format. Starting empty.")
    except (OSError, json.JSONDecodeError):
        print("THOR: Could not read memory file. Starting empty.")

    return []


def save_memory(memory):
    temporary_file = MEMORY_FILE.with_suffix(".tmp")

    try:
        temporary_file.write_text(
            json.dumps(memory, indent=4, ensure_ascii=False),
            encoding="utf-8"
        )
        temporary_file.replace(MEMORY_FILE)
        return True
    except OSError:
        print("THOR: Could not save memory.")
        return False


def safe_calculate(expression):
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
            operation = OPERATORS.get(type(node.op))
            if operation not in (operator.pos, operator.neg):
                raise ValueError("Operation not allowed.")
            return operation(evaluate(node.operand))

        if isinstance(node, ast.BinOp):
            operation = OPERATORS.get(type(node.op))

            if operation is None:
                raise ValueError("Operation not allowed.")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Power limit is 10.")

            result = operation(left, right)

            if isinstance(result, int) and result.bit_length() > 333:
                raise ValueError("Result is too large.")

            if isinstance(result, float):
                if not math.isfinite(result) or abs(result) > 1e100:
                    raise ValueError("Result is too large.")

            return result

        raise ValueError("Invalid expression.")

    return evaluate(tree)


memory = load_memory()
conversation_history = []

print("=" * 46)
print("       THOR AI ASSISTANT v2.2")
print("       PERSISTENT MEMORY ENABLED")
print("=" * 46)

print(f"THOR: Loaded {len(memory)} saved memories.")
print("Type 'help' to see commands.")
print("Type 'exit' to close Thor.")

while True:
    question = input("\nYou: ").strip()
    command = question.lower()

    if not question:
        continue

    if command in ["exit", "quit"]:
        print("THOR: Your memories are safely saved. See you, boss!")
        break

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

exit
    Close Thor.
""")
        continue

    if command.startswith("remember:"):
        fact = question[len("remember:"):].strip()

        if fact:
            memory.append(fact)

            if save_memory(memory):
                print("THOR: Memory saved permanently!")
        else:
            print("THOR: Tell me what to remember.")
        continue

    if command in [
        "what do you remember?",
        "what do you remember",
        "show memory"
    ]:
        if memory:
            print("THOR: Here's what I remember:")
            for number, fact in enumerate(memory, start=1):
                print(f"{number}. {fact}")
        else:
            print("THOR: I haven't saved anything yet.")
        continue

    if command.startswith("forget:"):
        try:
            number = int(question[len("forget:"):].strip())

            if 1 <= number <= len(memory):
                removed = memory.pop(number - 1)
                if save_memory(memory):
                    print(f"THOR: Removed: {removed}")
            else:
                print("THOR: Memory number not found.")
        except ValueError:
            print("THOR: Please enter a valid memory number.")
        continue

    if command == "forget memory":
        memory.clear()

        if save_memory(memory):
            print("THOR: All saved memories cleared.")
        continue

    if command in ["show history", "show conversation"]:
        if conversation_history:
            for item in conversation_history[-10:]:
                print("-", item)
        else:
            print("THOR: No conversation history yet.")
        continue

    if command.startswith("calculate:"):
        expression = question[len("calculate:"):].strip()

        try:
            result = safe_calculate(expression)
            print(f"THOR: Result = {result}")
            conversation_history.append(
                f"{expression} = {result}"
            )
        except (ValueError, SyntaxError, TypeError,
                ZeroDivisionError, OverflowError) as error:
            print(f"THOR: Calculation error: {error}")
        continue

    conversation_history.append(question)

    if len(conversation_history) > 20:
        conversation_history.pop(0)

    if "who are you" in command:
        print("THOR: I'm your personal Thor AI Lab assistant.")
        print("I can save memories and perform calculations.")
    elif "hello" in command or command == "hi":
        print("THOR: Hey boss! What are we building today?")
    else:
        print("THOR: I heard you say:")
        print(question)
        print("Try 'remember:' or 'calculate:' for my features.")
