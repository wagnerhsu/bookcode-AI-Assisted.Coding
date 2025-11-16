#!/usr/bin/env python3
from openai import OpenAI
client = OpenAI()  # reads .env file

stream = client.chat.completions.create(
  model = "gpt-4o",
  stream=True,
  messages = [
    {"role": "user",
     "content": "How do I use list comprehension in Python?"}
  ]
)

for chunk in stream:
    if chunk.choices[0].delta.content is not None:
        print(chunk.choices[0].delta.content, end="")