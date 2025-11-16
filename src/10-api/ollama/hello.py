#!/usr/bin/env python3
import ollama
response = ollama.chat(
    model="codellama", 
    options = {
        "temperature": 0.5,
        "num_predict": 1000 },  # corresponds to max_tokens at OpenAI
    messages = [
        { "role": "system",
          "content": "You are a programming assistant."},
        { "role": "user",
          "content": "How do I use list comprehension in Python?"} ] )

# print(response)

print("Done:         ", response["done"])         # True/False
print("Done reason:  ", response["done_reason"])  # "stop" at OpenAI
print("Output tokens:", response["eval_count"])  

print("Response message:")
print(response["message"]["content"].strip())

