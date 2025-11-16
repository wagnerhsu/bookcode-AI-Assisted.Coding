#!/usr/bin/env python3
from openai import OpenAI
client = OpenAI()  # reads .env file

completion = client.chat.completions.create(
  # model = "gpt-3.5-turbo",
  model = "gpt-4o-mini",
  messages = [
    # role the LLM should assume
    { "role": "system",
      "content": """You are a Python programming assistant.
                    You give short answers, two paragraphs max.
                    If possible, return code examples, no text."""},
      
    # example for first question + answer
    { "role": "user",
      "content": "How can I test if a variable contains a tuple?"},
    { "role": "assistant",
      "content": "`if isinstance(var, tuple) ...`"},
      
    # example for first question + answer      
    { "role": "user",
      "content": "How can I read the second element of a tuple."},
    { "role": "assistant",
      "content": "`second_element = my_tuple[1]`"},
      
    # new question
    {"role": "user",
     "content": "How do I convert a tuple into a list?"}
  ]
)

print(completion.choices[0].message.content)
# Output: `my_list = list(my_tuple)`
