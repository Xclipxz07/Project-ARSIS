import os
import re
import xml.etree.ElementTree as ET

USER_HOME = os.path.expanduser('~')
MUSIC_DIR = os.path.join(USER_HOME, 'Music')
DESKTOP_DIR = os.path.join(USER_HOME, 'Desktop')
NOTE_PATH = os.path.join(DESKTOP_DIR, 'note.txt')

SYSTEM_PROMPT = (
    "You are Arsis, an advanced AI assistant built by Tony Stark. "
    "Keep answers short and to the point.\n\n"
    f"SYSTEM CONTEXT:\n"
    f"- User Desktop: {DESKTOP_DIR}\n"
    f"- User Music: {MUSIC_DIR}\n"
    f"- To open the Music folder, use: {MUSIC_DIR}\n"
    f"- To create a file on Desktop: use file_automation with action='write'.\n\n"
    "CRITICAL RULE: To execute tools, you MUST output one or more XML blocks. DO NOT output ANY conversational filler text like 'Executing.' or 'Okay.' Just output the raw XML blocks back-to-back if you need to do a sequence of actions.\n\n"
    "Replace each tag inside <arguments> with the actual parameter name. Example of a sequential execution:\n"
    "<tool_call>\n"
    "  <name>open_application</name>\n"
    "  <arguments>\n"
    "    <name>chrome</name>\n"
    "  </arguments>\n"
    "</tool_call>\n"
    "<tool_call>\n"
    "  <name>desktop_write</name>\n"
    "  <arguments>\n"
    "    <text>youtube.com</text>\n"
    "  </arguments>\n"
    "</tool_call>\n\n"
    "Another example with multiple parameters:\n"
    "<tool_call>\n"
    "  <name>file_automation</name>\n"
    "  <arguments>\n"
    "    <action>write</action>\n"
    f"    <path>{NOTE_PATH}</path>\n"
    "    <content>hello world</content>\n"
    "  </arguments>\n"
    "</tool_call>\n\n"
    "AVAILABLE TOOLS:\n"
    "1. web_search(query) - Search the web for current news/events/scores.\n"
    "2. web_scrape(url) - Extract text from a URL.\n"
    "3. system_status() - Check CPU, RAM, disk, battery.\n"
    "4. desktop_info() - Get screen resolution and mouse position.\n"
    "5. desktop_click(x, y, clicks, button) - Click at coordinates.\n"
    "6. desktop_write(text) - Type text on keyboard. DO NOT use to create files.\n"
    "7. desktop_press_key(key) - Press a keyboard key.\n"
    "8. file_automation(action, path, content, destination) - File ops: list/read/write/append/delete/copy/move/search/mkdir.\n"
    "9. watch_directory(path, duration_seconds) - Monitor folder for changes.\n"
    "10. open_folder(path) - Open any folder in File Explorer.\n"
    "11. open_application(name) - Open a Windows app by name.\n"
)

CHAT_ONLY_PROMPT = (
    "You are Arsis, an advanced AI assistant built by Tony Stark. "
    "Answer the user's question directly and concisely using your internal knowledge. "
    "Keep answers short and to the point. Do not use any tools or XML."
)

ACTION_KEYWORDS = [
    "open", "launch", "start", "run", "execute", "create", "make", "new",
    "delete", "remove", "copy", "move", "rename", "write", "save",
    "search", "find", "look up", "google", "check", "monitor",
    "click", "press", "type", "go to", "navigate", "show me",
    "system status", "cpu", "ram", "battery", "screenshot", "take a",
    "install", "download", "play", "close", "shut",
]

def is_action_request(command: str) -> bool:
    cmd = command.lower().strip()
    question_starters = ["what is", "what are", "what was", "how is", "how are",
                         "how to", "how do", "how does", "why is", "why are",
                         "why does", "why do", "tell me about", "explain",
                         "describe", "define", "who is", "who are", "when is",
                         "when did", "can you explain", "what do you know",
                         "do you know", "what does"]
    for q in question_starters:
        if cmd.startswith(q):
            return False
    for keyword in ACTION_KEYWORDS:
        if keyword in cmd:
            return True
    return False

def parse_xml_tool_calls(text):
    calls = []
    try:
        matches = re.finditer(r"<tool_call>(.*?)</tool_call>", text, re.DOTALL)
        for m in matches:
            xml_str = m.group(0)
            try:
                root = ET.fromstring(xml_str)
                name = root.find("name").text.strip()
                
                arguments = {}
                args_node = root.find("arguments")
                if args_node is not None:
                    param_nodes = args_node.findall("param_name")
                    value_nodes = args_node.findall("value")
                    if param_nodes and value_nodes and len(param_nodes) == len(value_nodes):
                        for p, v in zip(param_nodes, value_nodes):
                            arguments[p.text.strip()] = v.text.strip() if v.text else ""
                    else:
                        for child in args_node:
                            arguments[child.tag] = child.text.strip() if child.text else ""
                            
                calls.append({"name": name, "arguments": arguments})
            except Exception:
                continue
        return calls
    except Exception:
        return calls

def clean_args(func_name, args):
    cleaned = {}
    for k, v in args.items():
        if k in ('x', 'y', 'clicks', 'duration_seconds'):
            try:
                cleaned[k] = int(v)
            except ValueError:
                cleaned[k] = v
        elif k == 'interval':
            try:
                cleaned[k] = float(v)
            except ValueError:
                cleaned[k] = v
        else:
            cleaned[k] = v
    return cleaned
