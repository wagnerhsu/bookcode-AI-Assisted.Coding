#!/usr/bin/env python3
from openai import OpenAI
client = OpenAI()  # reads .env file

def get_response(messages):
    completion = client.chat.completions.create(
        messages = messages,
        model = "gpt-4o-mini", # model name
        max_tokens = 150,      # max. output tokens
        temperature = 0.5      # control the randomness of the response (0-2)
    )
    return completion.choices[0].message.content.strip()

# main code
print("Welcome to your programming assistant!")
print("Type 'exit' to quit.")

# conversation including general instructions
conversation = []
conversation.append(
    {"role": "system",
     "content": """Respond code only if possible.
                   Keep explanations to a minimum 
                   (2 paragraphs max). Don't use
                   markdown."""})

# input loop
while True:
    prompt = input("You: ")
    if prompt.lower() == 'exit':
        print("Goodbye!")
        break

    conversation.append({"role": "user", "content": prompt})
    response = get_response(conversation)
    print("AI:")
    print(response)
    print()

    # Add AI response to conversation history
    conversation.append({"role": "assistant",
                         "content": response})

