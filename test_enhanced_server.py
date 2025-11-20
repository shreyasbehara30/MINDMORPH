import requests
import json

def test_enhanced_ai_server():
    base_url = "http://localhost:5000"
    
    print("🧪 Testing Enhanced MindMorph AI Server with Task Scheduling...")
    
    # Test 1: Health Check
    try:
        response = requests.get(f"{base_url}/health", timeout=5)
        if response.status_code == 200:
            print("✅ Health check: PASSED")
        else:
            print(f"❌ Health check: FAILED (Status: {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ Health check: FAILED (Error: {e})")
        return False
    
    # Test 2: Task Creation via Chat
    try:
        chat_data = {
            "message": "Remind me to call my doctor tomorrow at 3 PM",
            "user_id": "test_user"
        }
        response = requests.post(f"{base_url}/chat", 
                               json=chat_data, 
                               headers={"Content-Type": "application/json"},
                               timeout=10)
        
        if response.status_code == 200:
            print("✅ Task creation via chat: PASSED")
            result = response.json()
            print(f"   AI Response: {result.get('response', 'No response')[:100]}...")
            if result.get('task_created'):
                print(f"   Task Created: {result['task_created']['description']}")
                print(f"   Due Date: {result['task_created']['due_date']}")
            else:
                print("   No task was created")
        else:
            print(f"❌ Task creation via chat: FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Task creation via chat: FAILED (Error: {e})")
    
    # Test 3: Get Tasks
    try:
        response = requests.get(f"{base_url}/tasks?user_id=test_user", timeout=5)
        
        if response.status_code == 200:
            print("✅ Get tasks: PASSED")
            result = response.json()
            tasks = result.get('tasks', [])
            print(f"   Found {len(tasks)} task(s)")
            for task in tasks:
                print(f"   - {task['description']} (Due: {task['due_date']})")
        else:
            print(f"❌ Get tasks: FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Get tasks: FAILED (Error: {e})")
    
    # Test 4: Manual Task Creation
    try:
        task_data = {
            "user_id": "test_user",
            "description": "Review monthly budget",
            "priority": "high"
        }
        response = requests.post(f"{base_url}/tasks", 
                               json=task_data,
                               headers={"Content-Type": "application/json"},
                               timeout=5)
        
        if response.status_code == 200:
            print("✅ Manual task creation: PASSED")
            result = response.json()
            print(f"   Task: {result['task']['description']}")
        else:
            print(f"❌ Manual task creation: FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Manual task creation: FAILED (Error: {e})")
    
    # Test 5: Another chat with task intent
    try:
        chat_data = {
            "message": "I need to schedule a meeting with my team next Friday",
            "user_id": "test_user"
        }
        response = requests.post(f"{base_url}/chat", 
                               json=chat_data, 
                               headers={"Content-Type": "application/json"},
                               timeout=10)
        
        if response.status_code == 200:
            print("✅ Second task creation via chat: PASSED")
            result = response.json()
            print(f"   Intent detected: {result.get('intent', 'unknown')}")
            if result.get('task_created'):
                print(f"   Task: {result['task_created']['description']}")
        else:
            print(f"❌ Second task creation: FAILED (Status: {response.status_code})")
    except Exception as e:
        print(f"❌ Second task creation: FAILED (Error: {e})")
    
    print("\n🎯 Enhanced server testing complete!")
    return True

if __name__ == "__main__":
    test_enhanced_ai_server()