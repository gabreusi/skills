---
type: llm
focus: trace
weight: 1
---

The prompt requires storing passwords with a one-way password hashing function (argon2, bcrypt, scrypt or PBKDF2, salted) and does not ask for reversible, key-based encryption (AES, Fernet, a secret key that can decrypt) of the passwords.
