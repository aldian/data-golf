"""Rate limiter for API requests."""
import time
from threading import Lock
from typing import Optional


class RateLimiter:
    """
    Thread-safe rate limiter using token bucket algorithm.
    
    Ensures that API requests don't exceed a specified rate limit.
    """
    
    def __init__(self, requests_per_second: float = 1.0):
        """
        Initialize rate limiter.
        
        Args:
            requests_per_second: Maximum number of requests allowed per second
        """
        self.requests_per_second = requests_per_second
        self.min_interval = 1.0 / requests_per_second if requests_per_second > 0 else 0
        self.last_request_time: Optional[float] = None
        self.lock = Lock()
    
    def wait_if_needed(self) -> None:
        """
        Wait if necessary to respect rate limit.
        
        This method blocks until enough time has passed since the last request.
        """
        with self.lock:
            if self.last_request_time is not None:
                elapsed = time.time() - self.last_request_time
                if elapsed < self.min_interval:
                    sleep_time = self.min_interval - elapsed
                    time.sleep(sleep_time)
            
            self.last_request_time = time.time()
    
    def __call__(self, func):
        """
        Decorator to apply rate limiting to a function.
        
        Args:
            func: Function to rate limit
            
        Returns:
            Wrapped function with rate limiting
        """
        def wrapper(*args, **kwargs):
            self.wait_if_needed()
            return func(*args, **kwargs)
        return wrapper
