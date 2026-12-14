import os
from dotenv import load_dotenv
from openai import OpenAI
import argparse

def main():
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
    parser.add_argument("user_prompt", type=str, help="Enter your prompt here! Don't forget the quotation marks!")
    args = parser.parse_args()
    # Now we can access `args.user_prompt`
    prompt = args.user_prompt
    print(f"User Prompt: {prompt}")
    # response is a ChatCompletion object
    response = client.chat.completions.create(
        model="openrouter/free", # This grabs a random free LLM to use (since some free models rotate out)
        messages=[
            {
                "role": "user",
                "content": prompt,
            }
        ],
    )

    if response.usage is None:
        raise RuntimeError("Failed API Request: completions.create.usage is None")
    print(f"Prompt tokens: {response.usage.prompt_tokens}")
    print(f"Response tokens: {response.usage.completion_tokens}")
    print(f"Response: \n{response.choices[0].message.content}") # This is where the response is held
main()
