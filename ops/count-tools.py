import re
text = open("/mnt/e/devapp/toolapi/app/tool_registry.py").read()
m = re.search(r"SERVICE_TOOLS = \{(.*?)\n\}", text, re.S)
block = m.group(1)
names = re.findall(r'"([a-z][a-z0-9_]+)"', block)
services = {"cron", "json", "time", "regex", "hash", "remote"}
tool_names = [n for n in names if n not in services]
specs = re.findall(r'^    "([a-z][a-z0-9_]+)": \{', text, re.M)
print("SERVICE_TOOLS count", len(tool_names))
print("TOOL_SPECS count", len(specs))
missing = [n for n in tool_names if n not in specs]
print("missing specs", missing)
