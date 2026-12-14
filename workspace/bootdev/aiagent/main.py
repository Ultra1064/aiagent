import os
from dotenv import load_dotenv
from openai import OpenAI

def main():
    load_dotenv()
    api_key = os.environ.get("OPENROUTER_API_KEY")
    if api_key is None: # If a key isn't obtained
        raise RuntimeError("API Key not found")

    client = OpenAI( # This changes the default OpenAI URL to Openrouter
        base_url="https://openrouter.ai/api/v1",
        api_key=api_key, # This is a trailing comma, all it means is that it won't error if you have a comma at the last element of something.
    )

    response = client.chat.completions.create(
        model="openrouter/free", # This grabs a random free LLM to use (since some free models rotate out)
        messages=[
            {
                "role": "user",
                "content": "Why is Boot.dev such a great place to learn backend development? Use one paragraph maximum.",
            }
        ],
    )

    print(response.choices[0].message.content) # This is where the response is held
main()
