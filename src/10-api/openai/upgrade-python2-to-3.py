#!/usr/bin/env python3
import os
from openai import OpenAI
client = OpenAI()  # reads .env file

# recursively find all files in the given directory 
# with the specified extensions.
def find_files_with_extensions(directory, extensions):
    matching_files = []
    for root, _, files in os.walk(directory):
        for file in files:
            if any(file.endswith(ext) for ext in extensions):
                matching_files.append(os.path.join(root, file))
    return matching_files

# reads file, adds comments and writes the file back
def upgrade_p2to3(filename):
    # read file to process
    with open(filename, "r") as file:
        content = file.read()
    with open(filename + ".bak", "w") as backup:
        backup.write(content)
    # prepare role description and prompt 
    role = """You are a Python migration assistant.
        Your goal is to convert Python 2-specific code to 
        Python 3. Add comments to the code where non-trivial 
        changes have been made, or where further manual upgrades
        (e.g., to newer libraries/modules) may be required.
        Start your own comments with 'AI:'.

        Please also change the shebang line: 
        #!/usr/bin/env python3

        Remove the utf-8 encoding comment, if present.
        
        The functionality of the code MUST NOT be changed.

        Your response is the upgraded code only.
        DO NOT ADD EXPLANATIONS in your response. 
        DO NOT USE MARKDOWN to format your response."""
    prompt = f"""Please convert the following code from Python 2 
        to Python 3:\n\n{content}"""
    try:
        completion = client.chat.completions.create(
            model = "gpt-4o-mini",
            temperature = 0.3,
            messages = [ {"role": "system", "content": role},
                         {"role": "user",   "content": prompt} ] )
    except Exception as e:
        print("  An error occurred:", str(e))
        return
    if completion.choices[0].finish_reason != "stop":
        print("  Python 3 upgrade failed.")
        print("  Input Tokens:", completion.usage.prompt_tokens)
        print("  Output Tokens:", completion.usage.completion_tokens)
    else:
        new_code = completion.choices[0].message.content.strip()
        with open(filename, 'w') as file:
            file.write(new_code)
        print("  Python 3 upgrade done.")
        print("  Input Tokens:", completion.usage.prompt_tokens)
        print("  Output Tokens:", completion.usage.completion_tokens)

# main code
dir = "/Users/kofler/no-sync/coding-sample-files/tst"
extensions = [".py"]
files = find_files_with_extensions(dir, extensions)
for filename in files:
    print(filename)
    upgrade_p2to3(filename)
