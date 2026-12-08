from collections import deque
import os
import subprocess
import time
from google import genai
from google.genai import types

# Using Google AI studio (https://aistudio.google.com/), to generate the API key.
# The free tier is not sufficient for this project as the rate limits (Peak requests per minute (RPM), Peak input tokens per minute (TPM), Peak requests per day (RPD)),
# are reached in just a few seconds.
client = genai.Client()

class RateLimiter:
    def __init__(self, max_requests: int = 5, period_seconds: float = 60.0):
        self.max_requests = max_requests
        self.period_seconds = period_seconds
        self.timestamps = deque()

    def wait_if_needed(self):
        now = time.monotonic()

        # Drop timestamps older than 60 seconds
        while self.timestamps and now - self.timestamps[0] >= self.period_seconds:
            self.timestamps.popleft()

        # If we hit 5 requests in the current 60s window, sleep until the oldest expires
        if len(self.timestamps) >= self.max_requests:
            sleep_time = self.period_seconds - (now - self.timestamps[0]) + 1
            print(f"[Rate Limit] Hit {self.max_requests} RPM limit. Waiting {sleep_time:.1f}s until next minute...")
            time.sleep(sleep_time)

            # Clean up expired timestamps after waking up
            now = time.monotonic()
            while self.timestamps and now - self.timestamps[0] >= self.period_seconds:
                self.timestamps.popleft()

        self.timestamps.append(time.monotonic())

# Define tools with strict type hints and docstrings (Gemini reads these as schemas)
def read_file(filepath: str) -> str:
    """Reads and returns the source code of a Python file.

    Args:
        filepath: The path to the Python file to read.
    """
    print(f"[Tool] Reading {filepath}...")
    with open(filepath, "r", encoding="utf-8") as f:
        return f.read()

def write_file(filepath: str, content: str) -> str:
    """Writes raw Python test code to a file. Do not include markdown backticks.

    Args:
        filepath: Destination path for the test file (e.g., test_calculator.py).
        content: Raw, valid Python code to write to the file.
    """
    print(f"[Tool] Writing tests to {filepath}...")
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return f"Successfully wrote {len(content)} characters to {filepath}."

def run_pytest(test_filepath: str) -> str:
    """Executes pytest on a test file and returns the exit code and output.

    Args:
        test_filepath: Path to the pytest file to execute.
    """
    print(f"[Tool] Running pytest on {test_filepath}...")
    result = subprocess.run(
        ["pytest", "-v", test_filepath],
        capture_output=True,
        text=True,
    )
    return (
        f"Exit Code: {result.returncode}\n"
        f"STDOUT:\n{result.stdout}\n"
        f"STDERR:\n{result.stderr}"
    )

available_tools = {
    "read_file": read_file,
    "write_file": write_file,
    "run_pytest": run_pytest,
}

# Configure the agent's instructions, tools, and safety cap
def run_agent(target_file: str, max_turns: int = 10):
    test_file = f"test_{os.path.basename(target_file)}"
    limiter = RateLimiter(max_requests=5, period_seconds=60.0)

    config = types.GenerateContentConfig(
        system_instruction=(
            "As a senior Python QA engineer. Your job is to write thorough pytest "
            "unit tests covering normal behavior, edge cases, and exceptions.\n"
            "Follow these exact steps:\n"
            "1. Call `read_file` on the target file to understand its functions and imports.\n"
            "2. Call `write_file` to save raw Python test code (no ```python markdown fences).\n"
            "3. Call `run_pytest` on the newly created test file.\n"
            "4. If pytest fails because of an issue in your test code, fix it with `write_file` "
            "and re-run `run_pytest` until Exit Code is 0."
        ),
        tools=[read_file, write_file, run_pytest],
        # Automatic function calling is enabled by default; cap iterations to prevent infinite loops
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            maximum_remote_calls=max_turns
        ),
        temperature=0.2,
    )

    # Use chats.create() so the SDK maintains conversation history automatically
    chat = client.chats.create(model="gemini-3.8-flash", config=config)

    prompt = (
        f"Write and verify comprehensive pytest unit tests for `{target_file}` "
        f"and save them to `{test_file}`."
    )

    for turn in range(1, max_turns + 1):
        # Enforce the 5 RPM limit right before every Gemini API call
        limiter.wait_if_needed()
        print(f"[Turn {turn}] Sending request to Gemini...")
        response = chat.send_message(prompt)

        # If Gemini did not request any tool calls, the task is complete
        if not response.function_calls:
            print("\n--- Agent Summary ---")
            print(response.text)
            break

        # Execute all requested tool calls locally and bundle their responses
        function_responses = []
        for call in response.function_calls:
            func = available_tools.get(call.name.__str__())
            try:
                args = call.args or {}
                output = func(**args) if func else f"Unknown tool: {call.name}"
            except Exception as e:
                output = f"Error executing {call.name}: {e}"

            function_responses.append(
                types.Part.from_function_response(
                    name=call.name.__str__(),
                    response={"result": output},
                )
            )

        # Send tool outputs back to Gemini on the next turn
        prompt = function_responses
    else:
        print(f"\n[Warning] Reached max_turns ({max_turns}) before tests passed.")

    print("\n--- Agent Summary ---")
    print(response.text)

def main():
    try:
        #if len(sys.argv) != 2:
        # return
        
        file_path_from_args = ""
        
        file_path = file_path_from_args # input("File path: ")
        
        run_agent(file_path)
    except Exception as e:
        print(e)

if __name__ == "__main__":
    main()
