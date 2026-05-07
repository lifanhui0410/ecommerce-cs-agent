import os
import json
import time
from typing import Dict, Any, Optional

import redis


class RedisSessionStore:
    """
    Redis 会话状态存储。
    每个 session_id 对应一个 Redis key，用于保存当前多轮任务状态。
    """

    def __init__(self):
        self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.ttl_seconds = int(os.getenv("SESSION_TTL_SECONDS", "86400"))
        self.client = redis.from_url(
            self.redis_url,
            decode_responses=True
        )

    def _key(self, session_id: str) -> str:
        return f"cs_session:{session_id}"

    def get(self, session_id: str) -> Dict[str, Any]:
        raw = self.client.get(self._key(session_id))

        if not raw:
            return {}

        try:
            return json.loads(raw)
        except Exception:
            return {}

    def set(self, session_id: str, data: Dict[str, Any]):
        data["updated_at"] = int(time.time())

        self.client.setex(
            self._key(session_id),
            self.ttl_seconds,
            json.dumps(data, ensure_ascii=False)
        )

    def delete(self, session_id: str):
        self.client.delete(self._key(session_id))

    def ping(self) -> bool:
        return self.client.ping()


session_store = RedisSessionStore()
