"""
Simple server startup script for Windows
Runs uvicorn without reload and with proper error handling
"""
import os
import sys

# Set environment
os.environ['PYTHONPATH'] = '.'
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'

# Change to project directory
os.chdir(r'C:\Users\HP\Desktop\OneDrive\Documents\Recommendation engine')

# Run uvicorn
if __name__ == "__main__":
    import uvicorn
    
    print("🚀 Starting Recommendation Engine API Server...")
    print("📍 Server will be available at: http://127.0.0.1:8000")
    print("📚 Swagger UI: http://127.0.0.1:8000/docs")
    print("⚠️  Press CTRL+C to stop the server")
    print("-" * 60)
    
    try:
        uvicorn.run(
            "api.main:app",
            host="127.0.0.1",
            port=8000,
            reload=False,
            log_level="info",
            access_log=True
        )
    except KeyboardInterrupt:
        print("\n✅ Server stopped gracefully")
    except Exception as e:
        print(f"\n❌ Server error: {e}")
        sys.exit(1)
