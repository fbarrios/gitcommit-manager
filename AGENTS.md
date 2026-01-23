Project intent: Manage .gitcommit message files and provide tooling to review, commit, and clean them up.

- All generated files should use unix EOL. All generated files should end with a newline.
- For Python conventions see PYTHON.md

# Spec driven development
- If user asks for a "requirements" file they don't expect any code, but to create a .md file in the "prompt" directory following numeration and ending in -requirements (step one of spec driven development).
- If user asks for a "design" they don't expect any code, but to create a .md file in the "prompt" directory following numeration and ending in -design (step two of spec driven development).
- If user says "implement" they want you to write the code to do something into the filesystem. Do not ask for confirmation if they are telling you to implement. They expect code in their filesystem. Never ask for permission for creating a file if the user told you to "implement".
- Only write code if user asks you to.
- It is ok to ask clarification questions before starting a task if something is ambiguous or clearly wrong.

# .gitcommit
- After changing code create a .gitcommit-yyyymmddhhmmss file detailing the change made. First line of commit message must start with codex:  and be a brief summary of the change. Description of the commit message should come after one blank line and can be as descriptive as needed of the changes and how it affects the code, key functions. If in the same conversation user requests changes to the solution, don't create a gitcommit file but update it, rewriting the message only if it makes sense to add information about the latest request -- without forgetting that the original request is probably the commit message.
