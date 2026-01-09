"""API response caching utilities."""
import json
import hashlib
from pathlib import Path
from typing import Optional, Any
from datetime import datetime, timedelta

from src.config import settings
from src.utils.logger import setup_logger

logger = setup_logger("cache", "INFO")


class APICache:
    """File-based cache for API responses."""
    
    def __init__(self, cache_dir: Optional[Path] = None, ttl_hours: int = 24):
        """
        Initialize API cache.
        
        Args:
            cache_dir: Directory to store cache files (default: data/cache)
            ttl_hours: Time-to-live for cache entries in hours (default: 24)
        """
        self.cache_dir = cache_dir or (settings.data_dir / "cache")
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.ttl = timedelta(hours=ttl_hours)
        logger.debug(f"API cache initialized at {self.cache_dir}")
    
    def _get_cache_key(self, endpoint: str, params: dict) -> str:
        """
        Generate cache key from endpoint and parameters.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            
        Returns:
            Cache key (hash of endpoint + params)
        """
        # Sort params for consistent hashing
        sorted_params = json.dumps(params, sort_keys=True)
        cache_string = f"{endpoint}:{sorted_params}"
        return hashlib.md5(cache_string.encode()).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> Path:
        """Get file path for cache key."""
        return self.cache_dir / f"{cache_key}.json"
    
    def get(self, endpoint: str, params: dict) -> Optional[Any]:
        """
        Get cached response if available and not expired.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            
        Returns:
            Cached response data or None if not found/expired
        """
        cache_key = self._get_cache_key(endpoint, params)
        cache_path = self._get_cache_path(cache_key)
        
        if not cache_path.exists():
            logger.debug(f"Cache miss: {endpoint}")
            return None
        
        try:
            with open(cache_path, 'r') as f:
                cache_data = json.load(f)
            
            # Check if cache is expired
            cached_at = datetime.fromisoformat(cache_data['cached_at'])
            if datetime.now() - cached_at > self.ttl:
                logger.debug(f"Cache expired: {endpoint}")
                cache_path.unlink()  # Delete expired cache
                return None
            
            logger.info(f"✓ Cache hit: {endpoint} (cached {cached_at.strftime('%Y-%m-%d %H:%M:%S')})")
            return cache_data['response']
            
        except Exception as e:
            logger.warning(f"Error reading cache for {endpoint}: {e}")
            return None
    
    def set(self, endpoint: str, params: dict, response: Any) -> None:
        """
        Cache API response.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            response: Response data to cache
        """
        cache_key = self._get_cache_key(endpoint, params)
        cache_path = self._get_cache_path(cache_key)
        
        try:
            cache_data = {
                'endpoint': endpoint,
                'params': params,
                'response': response,
                'cached_at': datetime.now().isoformat(),
            }
            
            with open(cache_path, 'w') as f:
                json.dump(cache_data, f, indent=2, default=str)
            
            logger.debug(f"Cached response: {endpoint}")
            
        except Exception as e:
            logger.warning(f"Error caching response for {endpoint}: {e}")
    
    def clear(self, endpoint: Optional[str] = None) -> int:
        """
        Clear cache entries.
        
        Args:
            endpoint: If provided, only clear cache for this endpoint.
                     If None, clear all cache.
            
        Returns:
            Number of cache entries cleared
        """
        cleared = 0
        
        if endpoint is None:
            # Clear all cache
            for cache_file in self.cache_dir.glob("*.json"):
                cache_file.unlink()
                cleared += 1
            logger.info(f"Cleared all cache ({cleared} entries)")
        else:
            # Clear cache for specific endpoint
            for cache_file in self.cache_dir.glob("*.json"):
                try:
                    with open(cache_file, 'r') as f:
                        cache_data = json.load(f)
                    if cache_data.get('endpoint') == endpoint:
                        cache_file.unlink()
                        cleared += 1
                except Exception:
                    continue
            logger.info(f"Cleared cache for {endpoint} ({cleared} entries)")
        
        return cleared
    
    def get_stats(self) -> dict:
        """
        Get cache statistics.
        
        Returns:
            Dictionary with cache stats
        """
        total_entries = 0
        total_size = 0
        expired_entries = 0
        
        for cache_file in self.cache_dir.glob("*.json"):
            total_entries += 1
            total_size += cache_file.stat().st_size
            
            try:
                with open(cache_file, 'r') as f:
                    cache_data = json.load(f)
                cached_at = datetime.fromisoformat(cache_data['cached_at'])
                if datetime.now() - cached_at > self.ttl:
                    expired_entries += 1
            except Exception:
                continue
        
        return {
            'total_entries': total_entries,
            'total_size_mb': round(total_size / (1024 * 1024), 2),
            'expired_entries': expired_entries,
            'cache_dir': str(self.cache_dir),
        }
