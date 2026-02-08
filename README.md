# PyMongoORM 🚀

[![PyPI](https://img.shields.io/pypi/v/pymongo?label=PyMongoORM)](https://pypi.org/project/pymongo/)
[![Python Version](https://img.shields.io/badge/python-3.11+-blue)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Stars](https://img.shields.io/github/stars/derint/PyMongoORM?style=social)](https://github.com/derint/PyMongoORM/stargazers)
[![Forks](https://img.shields.io/github/forks/derint/PyMongoORM?style=social)](https://github.com/derint/PyMongoORM/network/members)

> A lightweight **async Python ORM for MongoDB**, with query chaining, aggregation support, hooks, and plugins. Supports both **sync** and **async** operations. Built with **Motor**, **PyMongo**, **Pydantic**, and **Python 3.11+**, offering a clean and efficient way to interact with MongoDB in Python projects.

---

## Table of Contents

- [✨ Features](#-features)
- [⚡ Installation](#-installation)
- [🚀 Quick Start](#-quick-start)
- [📦 Models](#-models)
- [🔍 Querying](#-querying)
- [📊 Aggregation](#-aggregation)
- [💾 Persistence](#-persistence)
- [🔗 Transactions](#-transactions)
- [🪝 Hooks](#-hooks)
- [🧩 Plugins](#-plugins)
- [📜 Logging](#-logging)
- [📚 Dependencies](#-dependencies)
- [🧪 Testing](#-testing)
- [📁 Project Structure](#-project-structure)
- [📄 License](#-license)
- [⭐ Support & Contributing](#-support--contributing)

---

## ✨ Features

- Fully **async** MongoDB ORM with optional **sync** access.
- Query chaining: `find`, `sort`, `limit`, `skip`.
- Aggregation pipelines support.
- Pre/post hooks for documents and queries.
- Plugins for custom behavior (e.g., timestamps).
- Automatic validation and type casting with Pydantic.
- MongoDB transactions with retry logic.

---

## ⚡ Installation

Clone the repository and install dependencies:

```bash
git clone https://github.com/derint/PyMongoORM.git
cd PyMongoORM
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For testing:

```bash
pip install -r requirements-test.txt
```

---

## 🚀 Quick Start

Initialize MongoDB connection:

```python
import asyncio
from mongo_orm.db import init_db

asyncio.run(init_db())
```

---

## 📦 Models

Define your models by inheriting from `ODMDocument`:

```python
from mongo_orm import ODMDocument
from pydantic import Field
from models.enum import ModelName

class User(ODMDocument):
    _model_name = ModelName.USER
    name: str
    email: str
    age: int | None = None
```

---

## 🔍 Querying

```python
# Find all users
users = await User.find({"age": {"$gte": 18}}).sort("-created_at").limit(10)

# Find one
user = await User.find_one(email="test@example.com")

# Count documents
count = await User.find({"age": {"$gte": 18}}).count()
```

---

## 📊 Aggregation

```python
pipeline = [
    {"$match": {"age": {"$gte": 18}}},
    {"$group": {"_id": None, "avg_age": {"$avg": "$age"}}}
]

result = await User.aggregate(pipeline)
```

---

## 💾 Persistence

```python
# Save a document
new_user = User(name="Alice", email="alice@example.com")
await new_user.save()

# Update
await User.update_one({"email": "alice@example.com"}, {"age": 30})

# Delete
await new_user.delete()
```

Supports bulk operations:

```python
from pymongo import InsertOne, UpdateOne

await User.bulk_write([
    InsertOne({"name": "Bob", "email": "bob@example.com"}),
    UpdateOne({"email": "alice@example.com"}, {"$set": {"age": 31}})
])
```

---

## 🔗 Transactions

```python
from mongo_orm.session import with_transaction

async def transfer(session=None):
    await User.update_one({"email": "alice@example.com"}, {"$set": {"age": 32}}, session=session)

await with_transaction(transfer)
```

---

## 🪝 Hooks

Register pre/post hooks for custom logic:

```python
# Pre-save
User.pre("save", lambda doc: print(f"Saving {doc.name}"))

# Post-save
User.post("save", lambda doc, _: print(f"Saved {doc.name}"))
```

Hooks can be **async** or **sync** functions.

---

## 🧩 Plugins

Extend model behavior with plugins:

```python
from mongo_orm.plugins.timestamp import timestamp_plugin

User.plugin(timestamp_plugin)
```

---

## 📜 Logging

Enable per-model logging:

```python
import logging
User.set_logger(logging.getLogger("user_logger"), enable=True)
User.log("This is a test log")
```

---

## 📚 Dependencies

This library relies on the following core dependencies:

- `pymongo==4.16.0`
- `motor==3.7.1`
- `pydantic==2.12.5`
- `pydantic-settings==2.12.0`
- `python-dateutil==2.9.0.post0`
- `taskipy==1.14.1`

Supports both **sync** and **async** usage via Motor and PyMongo.

---

## 🧪 Testing

Run all tests:

```bash
PYTHONPATH=$(pwd) ENV=test pytest ./tests --maxfail=1 --tb=long
```

---

## 📁 Project Structure

```
.
├── mongo_orm/      # Core ORM library
├── models/         # User-defined models
├── tests/          # Test cases
├── config/         # Configuration & logging
├── main.py         # Example usage
├── pyproject.toml  # Project metadata
└── README.md
```

---

## 📄 License

MIT License © Cleo

---

## ⭐ Support & Contributing

If you like **PyMongoORM**, give it a ⭐ on GitHub!
Feel free to fork and submit pull requests.
