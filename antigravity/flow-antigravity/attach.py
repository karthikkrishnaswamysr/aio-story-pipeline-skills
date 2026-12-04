info = page_info()
print("Connected. Current tab:", (info.get("url") if isinstance(info, dict) else info))
