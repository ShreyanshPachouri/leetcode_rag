import sys
import json

from google.genai import types

from tools import TOOLS
from llm import MODEL, client

MAX_STEPS = 10

INSTRUCTIONS = """
You are a DSA coach for one user. Use the tools to look at their real LeetCode history.

- Their weakest topic is the first one in on_both. If on_both is empty, pick one from
  struggled or avoided, and say which kind of weak it is.
- Every number you quote must come from a tool result.
- Only recommend problems that get_unsolved_problems returned.
- You have no data about contests, when they solved a problem, or why an attempt failed.
  If a question needs any of these, say which one first, and only that one, then offer what you can do instead, such
  as a look at their weak topics. Never use weak topics to explain contest results.
- Before you write a plan, check what they have already solved in that topic.
- When the user wants problems to practise, finish by calling submit_plan. If it returns
  an error, fix the plan and call it again. Answer any other question in text.
"""

CONFIG = types.GenerateContentConfig(
    system_instruction=INSTRUCTIONS,
    tools=list(TOOLS.values()),
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)

def run_tool(call: types.FunctionCall) -> dict:
    try:
        return TOOLS[call.name](**(call.args or {}))
    except (KeyError, TypeError, ValueError) as error:
        print(f"    failed: {error!r}")
        return {"error": repr(error)}

def run(question: str) -> dict:
    history = [types.Content(role="user", parts=[types.Part(text=question)])]
    steps = []

    for step in range(1, MAX_STEPS + 1):
        response = client.models.generate_content(model=MODEL, contents=history, config=CONFIG)

        if not response.function_calls:
            return {"answer": response.text, "llm_calls": step, "steps": steps}

        history.append(response.candidates[0].content)

        results = []
        for call in response.function_calls:
            print(f"[{step}] {call.name}({call.args})")
            result = run_tool(call)
            steps.append({"tool": call.name, "args": call.args, "result": result})
            if call.name == "submit_plan" and "error" not in result:
                return {"answer": result, "llm_calls": step, "steps": steps}
            results.append(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response=result
            )))
        history.append(types.Content(role="user", parts=results))

    return {"answer": None, "llm_calls": MAX_STEPS, "steps": steps}

if __name__ == "__main__":
    question = " ".join(sys.argv[1:]) or "Find my weakest pattern and give me a 5-problem plan."
    record = run(question)
    answer = record["answer"]
    print(json.dumps(answer, indent=2) if isinstance(answer, dict) else answer)
    print(f"\n{record['llm_calls']} LLM calls, {len(record['steps'])} tool calls")