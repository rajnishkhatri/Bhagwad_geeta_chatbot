# LangSmith Troubleshooting Guide

## Can't See "bhagavad-gita-chatbot" Project?

### ✅ Confirmed Working
Your project **EXISTS** and traces are being sent:
- Project ID: `6f5748cd-db6f-4861-91a7-d8cca980745c`
- Project Name: `bhagavad-gita-chatbot`
- Status: Active ✅

### Common Issues

#### 1. Wrong Account
- You have **91 projects** in your account
- Make sure you're logged into the correct LangSmith account
- Check your email associated with API key: `lsv2_pt_3277020ad190...`

#### 2. Project Not Selected
- Click the **project dropdown** at the top of the dashboard
- Scroll through the list to find `bhagavad-gita-chatbot`
- It's alphabetically early in the list (starts with 'b')

#### 3. Date Filter
- Check the **date/time filter** in dashboard
- Set it to "Last 24 hours" or "Last hour"
- Traces were just sent in the last few minutes

#### 4. Browser Cache
- Hard refresh: Cmd+Shift+R (Mac) or Ctrl+Shift+R (Windows)
- Try incognito/private window
- Try different browser

### Direct Access Links

**Primary Link:**
```
https://smith.langchain.com/projects?name=bhagavad-gita-chatbot
```

**Full Project URL:**
```
https://smith.langchain.com/o/6f5748cd-db6f-4861-91a7-d8cca980745c/projects/p/6f5748cd-db6f-4861-91a7-d8cca980745c
```

### Send More Test Traces

Run this to send multiple traces:
```bash
uv run python scripts/verify_langsmith.py
```

Or run the test suite:
```bash
uv run pytest tests/test_langsmith_integration_real.py -v
```

### Verify Traces Are Sending

Check the test output - you should see:
```
✅ Test trace sent successfully!
✅ Custom trace created
```

### API Key Verification

Run this to verify your API key:
```bash
uv run python -c "
from dotenv import load_dotenv
import os
from langsmith import Client

load_dotenv()
client = Client()
print('✅ Client connected')
print(f'API URL: {client.api_url}')

# List first 5 projects
projects = list(client.list_projects())[:5]
print(f'\\nYour projects (first 5):')
for p in projects:
    print(f'  - {p.name}')
"
```

### What You Should See in Dashboard

When viewing `bhagavad-gita-chatbot` project:

**Recent Traces:**
1. `langsmith_verification_test` - Tool execution
2. `bhagavad_gita_verse_lookup` - Verse lookup function
3. `RunnableSequence` - LangChain chain execution

**Trace Details:**
- Input: Query/function parameters
- Output: Results/responses  
- Latency: Execution time
- Tokens: If using LLM (not applicable for these tests)

### Screenshots to Help

Look for these UI elements:

1. **Top Navigation Bar:**
   - Projects dropdown (should show "bhagavad-gita-chatbot" when selected)
   - Date filter (set to recent)

2. **Left Sidebar:**
   - "Projects" link
   - "Datasets" link
   - "Playground" link

3. **Main Content:**
   - List of traces with timestamps
   - Each trace shows: Name, Status, Duration, Time

### Contact Support

If you still can't see it:
1. Check you're on the right workspace/organization
2. Verify API key permissions
3. Contact LangSmith support: support@langchain.com

---

**Last Updated:** October 11, 2025  
**Project Created:** Active and receiving traces ✅


