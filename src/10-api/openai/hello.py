#!/usr/bin/env python3
from openai import OpenAI
client = OpenAI()  # reads .env file

completion = client.chat.completions.create(
  # model = "gpt-4o",
  model = "gpt-3.5-turbo",
  # max_tokens=150,
  messages = [
    # {"role": "system",
    #  "content": "You are a programming assistant."},
    {"role": "user",
     "content": "How do I use list comprehension in Python?"}
  ]
)

print("Input Tokens:", completion.usage.prompt_tokens)
print("Output Tokens:", completion.usage.completion_tokens)
print("Total Tokens:", completion.usage.total_tokens)
print("Finish Reason:", completion.choices[0].finish_reason)

print("Response text:", completion.choices[0].message.content)

# print(completion)
