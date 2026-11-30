from databricks.sdk import WorkspaceClient

w = WorkspaceClient()

print("WorkspaceClient created successfully\n")

print("Available services:\n")
print(dir(w))