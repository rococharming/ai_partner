from pathlib import Path
from tempfile import TemporaryDirectory
import json


text = '{"name":"Alice", "age":18, "hobbies": ["reading", "swimming"]}'
try:
    user = json.loads(text)
except json.JSONDecodeError:
    print("JSON 格式有误")

