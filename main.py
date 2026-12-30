import os
from dotenv import load_dotenv
from openai import OpenAI, RateLimitError
import argparse
from prompts import system_prompt
from call_function import available_functions, call_function
# import json # Not used here anymore
import sys

# IMPORTANT NOTE: All packages and modules are objects, importing them binds them to a variable with the same name.

def main():
    MAX_ITERATIONS = 20
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None: # If a key isn't obtained
        raise RuntimeError("API Key not found")

    client = OpenAI( # This changes the default OpenAI URL to Openrouter
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key, # This is a trailing comma, all it means is that it won't error if you have a comma at the last element of something.
    )

    # prompt = "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum."
    parser = argparse.ArgumentParser(description="My super cool chatbot")
    parser.add_argument("user_prompt", type=str, help="Enter your prompt here! Don't forget the quotation marks!") # All of this adds arguments to running the code in the terminal. For example, this one adds -h and --help, as well as the prompt the user must input
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output") # This one adds --verbose as a bool
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    prompt = args.user_prompt
    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": prompt},
    ]
    success = False # This bool will be used after the loop to confirm if the AI succeeded
    for _ in range(MAX_ITERATIONS): # The LLM will run MAX_ITERATIONS times MAX to try and complete its task
        try:
            # response is a ChatCompletion object
            response = client.chat.completions.create(
                model="openrouter/free", # This grabs a random free LLM to use (since some free models rotate out)
                messages=messages,
                tools=available_functions,
            )
        except openai.RateLimitError:
            sys.exit("Daily rate limit reached. Please wait for reset or use credits.")

        if response.usage is None:
            raise RuntimeError("Failed API Request: completions.create.usage is None")

        message = response.choices[0].message
        messages.append(message) # This gives the LLM info for the next iteration

        # This loop ends when the model has not requested more tool calls
        if message.tool_calls: # Some models and providers return an empty list ([]) instead of None when they don't request any tools. If that happens, message.tool_calls is not None evaluates to True, the inner for loop does nothing, and your else branch never runs to print the final response and break. Using a truthiness check handles both None and []:
            for tool_call in message.tool_calls:
                # function_args = json.loads(tool_call.function.arguments or "{}") # Not used here anymore
                # print(f"Calling function: {tool_call.function.name}({function_args})")
                result_message = call_function(tool_call, args.verbose)
                if result_message["content"] is None:
                    raise Exception("Error: result_message.content is empty")
                messages.append(result_message) # This also gives the LLM info for the next iteration
                if args.verbose:
                    print(f"-> {result_message['content']}")
        else:
            if args.verbose:
                print(f"User prompt: {prompt}")
                print(f"Prompt tokens: {response.usage.prompt_tokens}")
                print(f"Response tokens: {response.usage.completion_tokens}")
            print(f"Response: \n{message.content}") # This is where the response is held
            success = True
            break # This breaks our loop early, the agent has completed its task
    if not success:
        sys.exit(f"Agent failed after looping {MAX_ITERATIONS} times") # Exits with code 1 automatically when using text
main()
