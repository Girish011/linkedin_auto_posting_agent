"""LLM API integrations for Claude and OpenAI."""

import asyncio
import time
from typing import AsyncGenerator, Optional, Dict, Any, List
from datetime import datetime, timedelta

import httpx
from anthropic import Anthropic, AsyncAnthropic
from anthropic.types import MessageParam
from openai import OpenAI, AsyncOpenAI
from openai.types.chat import ChatCompletionMessageParam

from src.config import settings
from src.utils.logging import get_logger, log_error

logger = get_logger(__name__)


class RetryableError(Exception):
    """Error that should trigger retry logic."""
    pass


class FatalError(Exception):
    """Error that should stop processing."""
    pass


class RateLimitError(Exception):
    """Rate limit exceeded error."""
    pass


class TokenLimitError(Exception):
    """Token limit exceeded error."""
    pass


async def fetch_with_retry(
    func,
    max_retries: int = 3,
    base_delay: float = 1.0,
    max_delay: float = 60.0,
) -> Any:
    """Execute function with exponential backoff retry.
    
    Args:
        func: Async function to execute
        max_retries: Maximum number of retries
        base_delay: Base delay in seconds
        max_delay: Maximum delay in seconds
        
    Returns:
        Function result
        
    Raises:
        FatalError: If all retries exhausted or non-retryable error
    """
    for attempt in range(max_retries):
        try:
            return await func()
        except RateLimitError as e:
            if attempt < max_retries - 1:
                # Exponential backoff with jitter
                delay = min(base_delay * (2 ** attempt), max_delay)
                wait_time = delay + (time.time() % 1)  # Add jitter
                logger.warning(
                    f"Rate limit hit, retry {attempt+1}/{max_retries} after {wait_time:.2f}s"
                )
                await asyncio.sleep(wait_time)
            else:
                logger.error(f"Rate limit retries exhausted: {e}")
                raise FatalError(f"Rate limit retries exhausted: {e}")
        except RetryableError as e:
            if attempt < max_retries - 1:
                delay = min(base_delay * (2 ** attempt), max_delay)
                wait_time = delay + (time.time() % 1)
                logger.warning(
                    f"Retryable error, retry {attempt+1}/{max_retries} after {wait_time:.2f}s: {e}"
                )
                await asyncio.sleep(wait_time)
            else:
                logger.error(f"Retries exhausted: {e}")
                raise FatalError(f"Retries exhausted: {e}")
        except (TokenLimitError, FatalError) as e:
            logger.error(f"Fatal error: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected error: {e}", exc_info=True)
            if attempt < max_retries - 1:
                delay = min(base_delay * (2 ** attempt), max_delay)
                await asyncio.sleep(delay)
            else:
                raise FatalError(f"Unexpected error after retries: {e}")
    
    raise FatalError("All retries exhausted")


class ClaudeClient:
    """Claude API client with rate limiting, retries, and token counting."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize Claude client.
        
        Args:
            api_key: Anthropic API key (defaults to settings)
        """
        self.api_key = api_key or settings.anthropic_api_key
        if not self.api_key:
            raise ValueError("Anthropic API key is required")
        
        self.client = Anthropic(api_key=self.api_key)
        self.async_client = AsyncAnthropic(api_key=self.api_key)
        self.model = "claude-sonnet-4-20250514"  # Latest Claude Sonnet
        self.max_tokens = 4096
        self.rate_limit_delay = 0.0
        self.last_request_time = 0.0
        
        logger.info("ClaudeClient initialized", extra={"model": self.model})
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text.
        
        Args:
            text: Text to count tokens for
            
        Returns:
            Number of tokens
        """
        try:
            # Use Anthropic's token counting
            count = self.client.count_tokens(text)
            return count
        except Exception as e:
            logger.warning(f"Token counting failed, using estimate: {e}")
            # Fallback: rough estimate (4 characters per token)
            return len(text) // 4
    
    def count_message_tokens(self, messages: List[MessageParam]) -> int:
        """Count tokens in messages.
        
        Args:
            messages: List of message parameters
            
        Returns:
            Total token count
        """
        total = 0
        for msg in messages:
            if isinstance(msg, dict):
                content = msg.get("content", "")
                if isinstance(content, str):
                    total += self.count_tokens(content)
                elif isinstance(content, list):
                    for item in content:
                        if isinstance(item, dict) and "text" in item:
                            total += self.count_tokens(item["text"])
        return total
    
    async def _check_rate_limit(self) -> None:
        """Check and enforce rate limits."""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        
        if time_since_last < self.rate_limit_delay:
            wait_time = self.rate_limit_delay - time_since_last
            logger.debug(f"Rate limiting: waiting {wait_time:.2f}s")
            await asyncio.sleep(wait_time)
        
        self.last_request_time = time.time()
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        stream: bool = False,
    ) -> str:
        """Generate text using Claude.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature (0-1)
            stream: Whether to stream the response
            
        Returns:
            Generated text
            
        Raises:
            RateLimitError: If rate limit exceeded
            TokenLimitError: If token limit exceeded
            FatalError: If generation fails
        """
        if max_tokens is None:
            max_tokens = self.max_tokens
        
        # Count input tokens
        input_tokens = self.count_tokens(prompt)
        if system_prompt:
            input_tokens += self.count_tokens(system_prompt)
        
        if input_tokens > 200000:  # Claude's context window limit
            raise TokenLimitError(f"Input tokens ({input_tokens}) exceed limit")
        
        messages: List[MessageParam] = [
            {"role": "user", "content": prompt}
        ]
        
        async def _generate() -> str:
            await self._check_rate_limit()
            
            try:
                if stream:
                    return await self._generate_streaming(
                        messages, system_prompt, max_tokens, temperature
                    )
                else:
                    response = await self.async_client.messages.create(
                        model=self.model,
                        max_tokens=max_tokens,
                        temperature=temperature,
                        system=system_prompt,
                        messages=messages,
                    )
                    
                    if response.content and len(response.content) > 0:
                        text = response.content[0].text
                        logger.info(
                            "Claude generation completed",
                            extra={
                                "input_tokens": response.usage.input_tokens,
                                "output_tokens": response.usage.output_tokens,
                                "model": self.model,
                            }
                        )
                        return text
                    else:
                        raise FatalError("Empty response from Claude")
            
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    # Rate limit - update delay
                    retry_after = e.response.headers.get("retry-after")
                    if retry_after:
                        self.rate_limit_delay = float(retry_after)
                    raise RateLimitError(f"Rate limit exceeded: {e}")
                elif e.response.status_code >= 500:
                    raise RetryableError(f"Server error: {e}")
                else:
                    raise FatalError(f"HTTP {e.response.status_code}: {e}")
            except Exception as e:
                if "rate limit" in str(e).lower():
                    raise RateLimitError(f"Rate limit: {e}")
                elif "token" in str(e).lower() and "limit" in str(e).lower():
                    raise TokenLimitError(f"Token limit: {e}")
                else:
                    raise RetryableError(f"Claude API error: {e}")
        
        return await fetch_with_retry(_generate, max_retries=3)
    
    async def _generate_streaming(
        self,
        messages: List[MessageParam],
        system_prompt: Optional[str],
        max_tokens: int,
        temperature: float,
    ) -> str:
        """Generate text with streaming.
        
        Args:
            messages: Message parameters
            system_prompt: System prompt
            max_tokens: Maximum tokens
            temperature: Temperature
            
        Returns:
            Complete generated text
        """
        await self._check_rate_limit()
        
        stream = await self.async_client.messages.create(
            model=self.model,
            max_tokens=max_tokens,
            temperature=temperature,
            system=system_prompt,
            messages=messages,
            stream=True,
        )
        
        text_parts = []
        async for event in stream:
            if event.type == "content_block_delta":
                if hasattr(event.delta, "text"):
                    text_parts.append(event.delta.text)
        
        return "".join(text_parts)
    
    async def generate_stream(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
    ) -> AsyncGenerator[str, None]:
        """Generate text with streaming.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Yields:
            Text chunks as they are generated
        """
        if max_tokens is None:
            max_tokens = self.max_tokens
        
        messages: List[MessageParam] = [
            {"role": "user", "content": prompt}
        ]
        
        await self._check_rate_limit()
        
        try:
            stream = await self.async_client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                temperature=temperature,
                system=system_prompt,
                messages=messages,
                stream=True,
            )
            
            async for event in stream:
                if event.type == "content_block_delta":
                    if hasattr(event.delta, "text"):
                        yield event.delta.text
        except httpx.HTTPStatusError as e:
            if e.response.status_code == 429:
                raise RateLimitError(f"Rate limit exceeded: {e}")
            raise RetryableError(f"Claude API error: {e}")


class OpenAIClient:
    """OpenAI API client (fallback for Claude)."""
    
    def __init__(self, api_key: Optional[str] = None):
        """Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key (defaults to settings)
        """
        self.api_key = api_key or settings.openai_api_key
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        
        self.client = OpenAI(api_key=self.api_key)
        self.async_client = AsyncOpenAI(api_key=self.api_key)
        self.model = "gpt-4-turbo-preview"
        self.max_tokens = 4096
        
        logger.info("OpenAIClient initialized", extra={"model": self.model})
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text (rough estimate).
        
        Args:
            text: Text to count tokens for
            
        Returns:
            Estimated number of tokens
        """
        # Rough estimate: 4 characters per token
        return len(text) // 4
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
    ) -> str:
        """Generate text using OpenAI.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature
            
        Returns:
            Generated text
        """
        if max_tokens is None:
            max_tokens = self.max_tokens
        
        messages: List[ChatCompletionMessageParam] = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})
        
        async def _generate() -> str:
            try:
                response = await self.async_client.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )
                
                if response.choices and len(response.choices) > 0:
                    text = response.choices[0].message.content
                    logger.info(
                        "OpenAI generation completed",
                        extra={
                            "input_tokens": response.usage.prompt_tokens,
                            "output_tokens": response.usage.completion_tokens,
                            "model": self.model,
                        }
                    )
                    return text or ""
                else:
                    raise FatalError("Empty response from OpenAI")
            
            except httpx.HTTPStatusError as e:
                if e.response.status_code == 429:
                    raise RateLimitError(f"Rate limit exceeded: {e}")
                elif e.response.status_code >= 500:
                    raise RetryableError(f"Server error: {e}")
                else:
                    raise FatalError(f"HTTP {e.response.status_code}: {e}")
            except Exception as e:
                if "rate limit" in str(e).lower():
                    raise RateLimitError(f"Rate limit: {e}")
                else:
                    raise RetryableError(f"OpenAI API error: {e}")
        
        return await fetch_with_retry(_generate, max_retries=3)


class LLMClient:
    """Unified LLM client with automatic fallback."""
    
    def __init__(
        self,
        primary_client: Optional[ClaudeClient] = None,
        fallback_client: Optional[OpenAIClient] = None,
    ):
        """Initialize LLM client with primary and fallback.
        
        Args:
            primary_client: Primary LLM client (Claude)
            fallback_client: Fallback LLM client (OpenAI)
        """
        try:
            self.primary = primary_client or ClaudeClient()
            logger.info("Primary LLM client: Claude")
        except Exception as e:
            logger.warning(f"Failed to initialize Claude client: {e}")
            self.primary = None
        
        try:
            self.fallback = fallback_client or OpenAIClient()
            logger.info("Fallback LLM client: OpenAI")
        except Exception as e:
            logger.warning(f"Failed to initialize OpenAI client: {e}")
            self.fallback = None
        
        if not self.primary and not self.fallback:
            raise ValueError("At least one LLM client must be available")
    
    async def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7,
        stream: bool = False,
    ) -> str:
        """Generate text with automatic fallback.
        
        Args:
            prompt: User prompt
            system_prompt: Optional system prompt
            max_tokens: Maximum tokens
            temperature: Temperature
            stream: Whether to stream
            
        Returns:
            Generated text
        """
        if self.primary:
            try:
                return await self.primary.generate(
                    prompt=prompt,
                    system_prompt=system_prompt,
                    max_tokens=max_tokens,
                    temperature=temperature,
                    stream=stream,
                )
            except Exception as e:
                logger.warning(f"Primary LLM failed, trying fallback: {e}")
                if self.fallback:
                    return await self.fallback.generate(
                        prompt=prompt,
                        system_prompt=system_prompt,
                        max_tokens=max_tokens,
                        temperature=temperature,
                    )
                else:
                    raise
        
        if self.fallback:
            return await self.fallback.generate(
                prompt=prompt,
                system_prompt=system_prompt,
                max_tokens=max_tokens,
                temperature=temperature,
            )
        
        raise FatalError("No LLM client available")
    
    def count_tokens(self, text: str) -> int:
        """Count tokens in text.
        
        Args:
            text: Text to count
            
        Returns:
            Token count
        """
        if self.primary:
            return self.primary.count_tokens(text)
        elif self.fallback:
            return self.fallback.count_tokens(text)
        return len(text) // 4  # Fallback estimate
