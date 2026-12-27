import sys
import subprocess
import urllib.parse
import os
import webbrowser


def main():
    if len(sys.argv) < 3:
        return

    action = sys.argv[1]
    query = sys.argv[2]

    if not query.strip():
        return

    if action == "web":
        encoded_query = urllib.parse.quote(query)
        url = f"https://www.google.com/search?q={encoded_query}"
        webbrowser.open(url)

    elif action == "gemini":
        # Note: ?prompt= auto-fill requires the "Send to Gemini" browser extension
        encoded_query = urllib.parse.quote(query)
        url = f"https://gemini.google.com/app?prompt={encoded_query}"
        webbrowser.open(url)

    elif action == "pc":
        encoded_query = urllib.parse.quote(query)
        # Windows Search URI
        url = f"search-ms:query={encoded_query}"
        try:
            os.startfile(url)
        except Exception:
            subprocess.Popen(["explorer.exe", url])


if __name__ == "__main__":
    main()

