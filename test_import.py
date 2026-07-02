try:
    import gateway
    print("Import successful!")
    with open("import_log.txt", "w") as f:
        f.write("Import successful!\n")
except Exception as e:
    print(f"Error: {e}")
    with open("import_log.txt", "w") as f:
        f.write(f"Error: {str(e)}\n")
    import traceback
    traceback.print_exc()
