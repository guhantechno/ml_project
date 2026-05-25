import os
import sys
import subprocess
import time
import signal
import sys

def print_banner():
    banner = """
    ========================================================================
     [AI FINANCIAL GUARDIAN] SMART BUDGETING, SAVING & PURCHASE ADVISOR
    ========================================================================
    Starting full-stack application...
    - FastAPI Backend: http://127.0.0.1:8000
    - Streamlit Dashboard: http://127.0.0.1:8501
    
    Initializing database and machine learning classification engine...
    Press Ctrl+C to terminate both servers cleanly.
    ========================================================================
    """
    print(banner)

def main():
    print_banner()

    # 1. Start FastAPI Backend (Uvicorn)
    # We run as a module: uvicorn backend.main:app --host 127.0.0.1 --port 8000
    backend_cmd = [
        sys.executable, "-m", "uvicorn", "backend.main:app",
        "--host", "127.0.0.1",
        "--port", "8000",
        "--log-level", "info"
    ]
    
    print("[SYSTEM] Spawning FastAPI backend server...")
    backend_proc = subprocess.Popen(
        backend_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # 2. Wait a few seconds for the backend to start up and seed mock data
    print("[SYSTEM] Waiting for database seeder & ML cold-start...")
    time.sleep(5)
    
    # 3. Start Streamlit Frontend
    # streamlit run frontend/app.py --server.port 8501
    frontend_cmd = [
        sys.executable, "-m", "streamlit", "run", "frontend/app.py",
        "--server.port", "8501",
        "--server.headless", "true"
    ]
    
    print("[SYSTEM] Spawning Streamlit frontend dashboard...")
    frontend_proc = subprocess.Popen(
        frontend_cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1
    )
    
    # Simple threads or loops to read stdout logs and dump them
    import threading
    
    def log_reader(pipe, name):
        try:
            for line in iter(pipe.readline, ''):
                if line:
                    print(f"[{name}] {line.strip()}")
        except Exception:
            pass
            
    t1 = threading.Thread(target=log_reader, args=(backend_proc.stdout, "BACKEND"), daemon=True)
    t2 = threading.Thread(target=log_reader, args=(frontend_proc.stdout, "FRONTEND"), daemon=True)
    
    t1.start()
    t2.start()
    
    print("\n[READY] Both servers are running. Open http://127.0.0.1:8501 in your browser!\n")
    
    try:
        while True:
            # Check if either process died
            if backend_proc.poll() is not None:
                print(f"[CRITICAL] Backend server exited with code {backend_proc.returncode}")
                break
            if frontend_proc.poll() is not None:
                print(f"[CRITICAL] Frontend server exited with code {frontend_proc.returncode}")
                break
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[SYSTEM] Terminating servers...")
    finally:
        # Shutdown cleanly
        try:
            if os.name == 'nt':
                # Windows taskkill to ensure subprocess tree dies cleanly
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(backend_proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                subprocess.run(['taskkill', '/F', '/T', '/PID', str(frontend_proc.pid)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            else:
                backend_proc.terminate()
                frontend_proc.terminate()
        except Exception:
            pass
        print("[SYSTEM] Servers terminated. Goodbye!")

if __name__ == "__main__":
    main()
