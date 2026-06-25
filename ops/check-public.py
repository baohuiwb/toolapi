import json, urllib.request
UA = "curl/8.0"
req = urllib.request.Request("https://toolapi.org/for-ai.json", headers={"User-Agent": UA})
d = json.load(urllib.request.urlopen(req))
print("version", d["version"])
print("tools", len(d["all_tools"]))
print("resources", d["mcp"]["resources_count"])
print("prompts", d["mcp"]["prompts_count"])
req2 = urllib.request.Request("https://toolapi.org/workflows.json", headers={"User-Agent": UA})
w = json.load(urllib.request.urlopen(req2))
print("workflows", w.get("count"))
