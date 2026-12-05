
import ast
import math
import operator

# Safe calculator: only permits basic arithmetic operations.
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


def safe_calculate(expression):
    tree = ast.parse(expression, mode="eval")

    def evaluate(node):
        if isinstance(node, ast.Expression):
            return evaluate(node.body)

        if isinstance(node, ast.Constant):
            if type(node.value) not in (int, float):
                raise ValueError("Only numbers are allowed.")
            return node.value

        if isinstance(node, ast.BinOp):
            operation = OPERATORS.get(type(node.op))

            if operation not in [
                operator.add, operator.sub, operator.mul,
                operator.truediv, operator.floordiv,
                operator.mod, operator.pow
            ]:
                raise ValueError("Operation not allowed.")

            left = evaluate(node.left)
            right = evaluate(node.right)

            if isinstance(node.op, ast.Pow) and abs(right) > 10:
                raise ValueError("Power limit is 10.")

            result = operation(left, right)

            if not math.isfinite(result) or abs(result) > 1e100:
                raise ValueError("Result is too large.")

            return result

        if isinstance(node, ast.UnaryOp):
            operation = OPERATORS.get(type(node.op))
            if operation not in (operator.pos, operator.neg):
                raise ValueError("Operation not allowed.")
            return operation(evaluate(node.operand))

        raise ValueError("Invalid expression.")

    return evaluate(tree)


memory = []
conversation_history = []

print("=" * 45)
print("       THOR AI ASSISTANT v2.1")
print("       MEMORY + CALCULATOR")
print("=" * 45)

print("Hello boss! I'm ready.")
print("Type 'help' to see my commands.")
print("Type 'exit' to close Thor.")

while True:
    question = input("\nYou: ").strip()
    command = question.lower()

    if not question:
        continue

    if command in ["exit", "quit"]:
        print("THOR: See you next time, boss!")
        break

    if command == "help":
        print("""
THOR COMMANDS:

remember: <something>
    Save information in session memory.

what do you remember?
    Recall saved information.

forget memory
    Clear session memory.

show history
    Show recent conversation.

calculate: <expression>
    Calculate a mathematical expression.
    Example: calculate: (250 * 15) / 100

exit
    Close Thor.
""")
        continue

    if command.startswith("remember:"):
        fact = question[len("remember:"):].strip()

        if fact:
            memory.append(fact)
            print("THOR: I've saved that in our current session.")
        else:
            print("THOR: Tell me what you'd like me to remember.")
        continue

    if command in ["what do you remember?", "what do you remember", "show memory"]:
        if memory:
            print("THOR: Here's what I remember:")
            for number, fact in enumerate(memory, start=1):
                print(f"{number}. {fact}")
        else:
            print("THOR: I haven't saved anything yet, boss.")
        continue

    if command == "forget memory":
        memory.clear()
        print("THOR: Session memory cleared.")
        continue

    if command in ["show history", "show conversation"]:
        if conversation_history:
            print("THOR: Recent conversation:")
            for message in conversation_history[-10:]:
                print(f"- {message}")
        else:
            print("THOR: No conversation history yet.")
        continue

    if command.startswith("calculate:"):
        expression = question[len("calculate:"):].strip()

        try:
            result = safe_calculate(expression)
            print(f"THOR: Result = {result:g}")
            conversation_history.append(
                f"Calculation: {expression} = {result:g}"
            )
        except (ValueError, SyntaxError, TypeError, ZeroDivisionError,
                OverflowError) as error:
            print(f"THOR: I couldn't calculate that: {error}")
        continue

    conversation_history.append(question)

    if len(conversation_history) > 20:
        conversation_history.pop(0)

    if "who are you" in command:
        print("THOR: I'm your personal Thor AI Lab assistant.")
        print("I can remember facts and perform calculations.")

    elif "hello" in command or command == "hi":
        print("THOR: Hey boss! What are we building today?")

    else:
        print("THOR: I heard you say:")
        print(question)
        print("Try 'remember:' or 'calculate:' to use my features.")
