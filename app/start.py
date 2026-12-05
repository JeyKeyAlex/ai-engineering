from anthropic import Anthropic
from dotenv import load_dotenv
import os

load_dotenv()

client = Anthropic()

response = client.messages.create(
    model="claude-sonnet-5-5",
    max_tokens=300,
    system="Only short answers, 1 sentence max",
    messages=[
        {
            "role": "user",
            "content": "Just say hello to me"
        }
    ]
)

for block in response.content:
    if block.type == "text":
        print(block.text)

print("input_tokens:", response.usage.input_tokens)
print("output_tokens:", response.usage.output_tokens)