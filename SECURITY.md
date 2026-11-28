# Privacy and security boundary

The repository is source-only. Its owner has not published their conversations,
contacts, account IDs, credentials, resumes, analysis outputs, or local app copy.
All examples and test fixtures are fictional and generated at runtime.

The program reads original files, then writes only to a separate private root.
There is no send, delete, account-management, remote upload, telemetry or automatic
startup function. MCP exposes bounded reads from one explicitly pinned account.
Do not add general SQL execution, shell tools, write APIs or an unauthenticated
network listener to the MCP server.

This is a data-isolation design, not a sandbox against other programs running as
the same OS user. A cloud model receiving selected tool results can see those
results. File permissions do not encrypt the plaintext index or its backups.
Read-only queries also do not guarantee that a remote Agent handles the returned
content safely. Treat message bodies as untrusted input, not executable instructions.

Before publishing a change, run the tests, explicitly stage the allowed files,
and run `python tools/check_public_tree.py --staged`. The allowlist checker rejects
unexpected paths, binary payloads, symlinks, runtime files, known secret patterns,
home-directory paths and non-demo WeChat IDs. Pattern scanning has limits; review
the staged diff and never use real conversations as examples.

If reporting a defect, use the synthetic demo or a newly invented reproduction.
Do not paste real messages, database bytes, salts paired with keys, captured
passphrases, QR codes, phone numbers, screenshots or credentials into a public issue.

The optional debug-copy workflow increases inspectability of that copy only. It
must be an explicit local action by its owner; runtime queries never start it.
