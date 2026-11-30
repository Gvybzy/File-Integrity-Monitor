
from core.hasher import calculate_file_hash

# Create a sample file
with open("sample.txt", "w") as file:
  file.write("Hello World!")

# Generate its SHA-256 hash
result = calculate_file_hash("sample.txt")

print("File: sample.txt")
print("SHA-256:", result)
print("Hash Length:", len(result) if result else 0)
