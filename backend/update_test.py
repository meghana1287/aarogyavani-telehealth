import re

file_path = "test_multilingual.py"
with open(file_path, "r", encoding="utf-8") as f:
    content = f.read()

content = content.replace("నాకు జ్వరం మరియు దగ్గు ఉంది", "జ్వరం")

with open(file_path, "w", encoding="utf-8") as f:
    f.write(content)
