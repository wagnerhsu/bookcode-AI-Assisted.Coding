#!/usr/bin/env python3

# pip install groq, pip install python-dotenv
import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

completion = client.chat.completions.create(
    # model="llama3-8b-8192",
    model="llama3-70b-8192",
    # model="mixtral-8x7b-32768",
    messages=[
        {  "role": "user",
           "content": "How do I use list comprehension in Python?", }  ] )


print("finish_reason:", completion.choices[0].finish_reason)
print("input token:",   completion.usage.prompt_tokens)
print("output token:",  completion.usage.total_tokens)
print()
print(completion.choices[0].message.content)
