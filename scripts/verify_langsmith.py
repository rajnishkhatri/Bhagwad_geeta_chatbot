"""Verify LangSmith connection and list projects.

This script checks your LangSmith configuration and lists all projects.
"""

import os
from dotenv import load_dotenv
from langsmith import Client

# Load environment variables
load_dotenv()

def main():
    print("=" * 70)
    print("🔍 LangSmith Configuration Check")
    print("=" * 70)
    
    # Check environment variables
    tracing = os.getenv("LANGCHAIN_TRACING_V2")
    project = os.getenv("LANGCHAIN_PROJECT")
    api_key = os.getenv("LANGCHAIN_API_KEY")
    
    print(f"\n📋 Environment Variables:")
    print(f"   LANGCHAIN_TRACING_V2: {tracing}")
    print(f"   LANGCHAIN_PROJECT: {project}")
    print(f"   LANGCHAIN_API_KEY: {'✅ Set (' + api_key[:20] + '...)' if api_key else '❌ Not set'}")
    
    if not api_key:
        print("\n❌ Error: LANGCHAIN_API_KEY not set!")
        print("   Please set it in your .env file")
        return
    
    # Connect to LangSmith
    print(f"\n🔌 Connecting to LangSmith...")
    try:
        client = Client()
        print(f"   ✅ Connected to: {client.api_url}")
    except Exception as e:
        print(f"   ❌ Connection failed: {e}")
        return
    
    # List all projects
    print(f"\n📂 Your LangSmith Projects:")
    try:
        projects = list(client.list_projects())
        
        if not projects:
            print("   ⚠️  No projects found yet")
            print(f"   💡 Project '{project}' will be created automatically")
            print("      when you send your first trace")
        else:
            print(f"   Found {len(projects)} project(s):\n")
            for i, proj in enumerate(projects, 1):
                is_current = "👉 " if proj.name == project else "   "
                print(f"   {is_current}{i}. {proj.name}")
                if hasattr(proj, 'description') and proj.description:
                    print(f"      Description: {proj.description}")
                if hasattr(proj, 'id'):
                    print(f"      ID: {proj.id}")
                print()
    except Exception as e:
        print(f"   ❌ Failed to list projects: {e}")
        return
    
    # Send a test trace
    print(f"📤 Sending test trace to project '{project}'...")
    try:
        from langsmith import traceable
        
        @traceable(run_type="tool", name="langsmith_verification_test")
        def test_function():
            return {"status": "success", "message": "LangSmith is working!"}
        
        result = test_function()
        print(f"   ✅ Test trace sent successfully!")
        print(f"   📊 Result: {result}")
    except Exception as e:
        print(f"   ⚠️  Failed to send trace: {e}")
    
    # Final instructions
    print(f"\n" + "=" * 70)
    print("✅ Setup Complete!")
    print("=" * 70)
    print(f"\n🌐 View your traces at:")
    print(f"   https://smith.langchain.com")
    print(f"\n💡 Tips:")
    print(f"   - Traces appear within a few seconds")
    print(f"   - Select project: {project}")
    print(f"   - Look for trace: 'langsmith_verification_test'")
    print(f"   - Run tests with: uv run pytest tests/test_langsmith_integration_real.py -v")
    print()

if __name__ == "__main__":
    main()


