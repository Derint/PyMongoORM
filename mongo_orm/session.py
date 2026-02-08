# mongo_odm/session.py

import asyncio
from pymongo.errors import PyMongoError, OperationFailure
from config.logger import get_logger
from mongo_orm import db

logger = get_logger("App Log")


async def with_transaction(fn, retries: int = 1):
    """
    Run a function with a MongoDB transaction using the global collections.client.
    fn: async function that accepts a 'session' keyword argument
    """
    if not db.collections:
        raise RuntimeError("MongoDB not initialized. Call init_db() first.")

    client = db.get_client()
    attempt = 0

    while attempt < retries:
        session = await client.start_session()
        try:
            async with session.start_transaction():
                result = await fn(session=session)
                await session.commit_transaction()
                return result
        except PyMongoError as e:
            is_retryable = False
            if isinstance(e, OperationFailure):
                # transient transaction error labels
                is_retryable = any(
                    label in e.details.get("errorLabels", [])
                    for label in [
                        "TransientTransactionError",
                        "UnknownTransactionCommitResult",
                    ]
                )
            if not is_retryable or attempt == retries - 1:
                logger.error(f"Transaction failed: {e}")
                raise
            delay = 0.05 * (2**attempt)
            logger.warning(
                f"Retrying transaction in {delay:.2f}s due to transient error..."
            )
            await asyncio.sleep(delay)
            attempt += 1
        finally:
            await session.end_session()


def with_session(session):
    """
    Return kwargs for Motor methods that accept a session.
    Example: collection.find(filter, **with_session(sess))
    """
    return {"session": session} if session else {}
