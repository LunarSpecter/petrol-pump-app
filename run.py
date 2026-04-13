import uvicorn
import webbrowser
import threading
import time

def open_browser():
    time.sleep(2)
    webbrowser.open("http://localhost:8000")

if __name__ == "__main__":
    # Start browser after a delay
    threading.Thread(target=open_browser, daemon=True).start()
    
    # Run the FastAPI application
    uvicorn.run("backend.main:app", host="0.0.0.0", port=8000, reload=True)