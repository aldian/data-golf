"""Base API client for DataGolf API."""
from typing import Any, Dict, Optional
import requests
from tenacity import (
    retry,
    stop_after_attempt,
    wait_exponential,
    retry_if_exception_type,
)

from src.config import settings
from src.utils.logger import setup_logger
from src.utils.rate_limiter import RateLimiter
from src.utils.cache import APICache


logger = setup_logger("datagolf.api", settings.log_level, settings.log_file)


class DataGolfAPIError(Exception):
    """Base exception for DataGolf API errors."""
    pass


class DataGolfAPIClient:
    """
    Base client for interacting with the DataGolf API.
    
    Handles authentication, rate limiting, retries, and error handling.
    """
    
    def __init__(
        self,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        rate_limit: Optional[float] = None,
        timeout: Optional[int] = None,
        max_retries: Optional[int] = None,
    ):
        """
        Initialize the API client.
        
        Args:
            api_key: DataGolf API key (defaults to settings)
            base_url: Base URL for API (defaults to settings)
            rate_limit: Requests per second (defaults to settings)
            timeout: Request timeout in seconds (defaults to settings)
            max_retries: Maximum number of retries (defaults to settings)
        """
        self.api_key = api_key or settings.datagolf_api_key
        self.base_url = base_url or settings.api_base_url
        self.timeout = timeout or settings.api_timeout
        self.max_retries = max_retries or settings.api_max_retries
        
        if not self.api_key:
            raise ValueError("API key is required. Set DATAGOLF_API_KEY in .env file.")
        
        # Initialize rate limiter
        rate = rate_limit if rate_limit is not None else settings.api_rate_limit
        self.rate_limiter = RateLimiter(requests_per_second=rate)
        
        # Initialize cache
        self.cache = APICache(ttl_hours=24)
        
        # Session for connection pooling
        self.session = requests.Session()
        self.session.headers.update({
            "Accept": "application/json",
        })
    
    def _build_url(self, endpoint: str, params: Optional[Dict[str, Any]] = None) -> str:
        """
        Build the full URL for an API endpoint.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            
        Returns:
            Full URL with query parameters
        """
        # Add API key to params
        if params is None:
            params = {}
        params["key"] = self.api_key
        
        url = f"{self.base_url}/{endpoint}"
        return url
    
    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        retry=retry_if_exception_type((requests.exceptions.RequestException, requests.exceptions.Timeout)),
        reraise=True,
    )
    def _make_request(
        self,
        method: str,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> requests.Response:
        """
        Make an HTTP request with retry logic.
        
        Args:
            method: HTTP method (GET, POST, etc.)
            endpoint: API endpoint path
            params: Query parameters
            **kwargs: Additional arguments to pass to requests
            
        Returns:
            Response object
            
        Raises:
            DataGolfAPIError: If the request fails after retries
        """
        # Apply rate limiting
        self.rate_limiter.wait_if_needed()
        
        url = self._build_url(endpoint, params)
        
        logger.debug(f"Making {method} request to {endpoint}")
        
        try:
            response = self.session.request(
                method=method,
                url=url,
                params=params,
                timeout=self.timeout,
                **kwargs,
            )
            response.raise_for_status()
            return response
            
        except requests.exceptions.HTTPError as e:
            logger.error(f"HTTP error for {endpoint}: {e}")
            raise DataGolfAPIError(f"HTTP error: {e}") from e
        except requests.exceptions.Timeout as e:
            logger.error(f"Timeout for {endpoint}: {e}")
            raise DataGolfAPIError(f"Request timeout: {e}") from e
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error for {endpoint}: {e}")
            raise DataGolfAPIError(f"Request failed: {e}") from e
    
    def get(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> Dict[str, Any]:
        """
        Make a GET request to the API with caching.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            **kwargs: Additional arguments to pass to requests
            
        Returns:
            JSON response as dictionary
        """
        params = params or {}
        
        # Check cache first
        cached_response = self.cache.get(endpoint, params)
        if cached_response is not None:
            return cached_response
        
        # Cache miss - make API request
        response = self._make_request("GET", endpoint, params, **kwargs)
        data = response.json()
        
        # Cache successful response
        self.cache.set(endpoint, params, data)
        
        return data
    
    def get_raw(
        self,
        endpoint: str,
        params: Optional[Dict[str, Any]] = None,
        **kwargs,
    ) -> requests.Response:
        """
        Make a GET request and return raw response.
        
        Useful for non-JSON responses or when you need the full response object.
        
        Args:
            endpoint: API endpoint path
            params: Query parameters
            **kwargs: Additional arguments to pass to requests
            
        Returns:
            Response object
        """
        return self._make_request("GET", endpoint, params, **kwargs)
    
    def close(self) -> None:
        """Close the session."""
        self.session.close()
    
    def __enter__(self):
        """Context manager entry."""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        self.close()
