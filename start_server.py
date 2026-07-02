import os

# Write to a file immediately to prove we're running
with open("running.txt", "w") as f:
    f.write("Script started\n")
    f.flush()

print("Starting server...")

os.chdir(os.path.dirname(os.path.abspath(__file__)))

with open("running.txt", "a") as f:
    f.write("Changed directory\n")
    f.flush()

try:
    import uvicorn
    with open("running.txt", "a") as f:
        f.write("Imported uvicorn\n")
        f.flush()
    
    import gateway
    with open("running.txt", "a") as f:
        f.write("Imported gateway\n")
        f.flush()
    
    with open("running.txt", "a") as f:
        f.write("Starting uvicorn...\n")
        f.flush()
    
    uvicorn.run(gateway.app, host="0.0.0.0", port=8001)
    
except Exception as e:
    with open("error.txt", "w") as f:
        f.write(f"Error: {str(e)}\n")
        import traceback
        f.write(traceback.format_exc())
    raise
