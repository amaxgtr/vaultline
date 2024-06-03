"""
Vaultline Internal Event Bus
Lightweight pub/sub for internal service communication.
Backed by Redis Streams in production.

Owner: platform-team
Churn: LOW
"""

import logging
from typing import Callable, Dict, List, Any

logger = logging.getLogger(__name__)


class EventBus:
    """
    Simple synchronous event bus.
    Production version uses Redis Streams with consumer groups.
    """

    _subscribers: Dict[str, List[Callable]] = {}

    def publish(self, event_type: str, payload: Any) -> None:
        handlers = self._subscribers.get(event_type, [])
        for handler in handlers:
            try:
                handler(payload)
            except Exception as e:
                logger.error(f"Handler failed for {event_type}: {e}")

    def subscribe(self, event_type: str, handler: Callable) -> None:
        self._subscribers.setdefault(event_type, []).append(handler)

    def unsubscribe(self, event_type: str, handler: Callable) -> None:
        if event_type in self._subscribers:
            self._subscribers[event_type].remove(handler)
