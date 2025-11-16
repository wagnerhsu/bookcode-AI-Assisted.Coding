#!/usr/bin/env python3
from openai import OpenAI
client = OpenAI()  # reads .env file

# read file to process
with open('sample.py', 'r') as file:
    file_contents = file.read()

# prepare role description and prompt 
role = """You are a programming assistant. You analyze code 
  and return an improved version of it. Organize code into 
  functions where possible. Include code comments where 
  necessary.
  You return code ONLY! DO NOT ADD EXPLANATIONS. 
  DO NOT USE MARKDOWN."""
prompt = f"Optimize the following code:\n\n{file_contents}"

completion = client.chat.completions.create(
    # model = "gpt-4o-mini",
    model = "gpt-4o",
    temperature = 0.5,
    messages = [ {"role": "system", "content": role},
                {"role": "user",   "content": prompt} ] )

print("Input Tokens:", completion.usage.prompt_tokens)
print("Output Tokens:", completion.usage.completion_tokens)
print("Finish Reason:", completion.choices[0].finish_reason)

if completion.choices[0].finish_reason != "stop":
    print("Code optimization failed.")
else:
    new_code = completion.choices[0].message.content.strip()
    with open('sample-improved.py', 'w') as file:
        file.write(new_code)
    print("\nImproved code\n\n")
    print(new_code)
