"""
Exa AI Research Tool - Production Implementation
Following Anthropic's best practices for AI tool design

This tool consolidates Exa's search capabilities into a single, intelligent interface
that auto-detects search modes and optimizes for both agents and humans.
"""

import os
import json
import time
import hashlib
import logging
from typing import Dict, List, Optional, Union, Any, Literal
from dataclasses import dataclass, asdict
from datetime import datetime, timedelta
import requests
from urllib.parse import urlparse, quote_plus
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class SearchScope:
    """Define search scope and filters"""
    domains: Optional[List[str]] = None
    recency: Optional[Literal["past_hour", "past_day", "past_week", "past_month", "past_year"]] = None
    language: Optional[str] = None
    country: Optional[str] = None
    category: Optional[Literal["general", "news", "academic", "social", "forum"]] = None

@dataclass
class SearchResult:
    """Individual search result"""
    title: str
    url: str
    content: str
    published_date: Optional[str] = None
    author: Optional[str] = None
    domain: Optional[str] = None
    relevance_score: Optional[float] = None

@dataclass
class ResearchPhase:
    """Research phase information"""
    phase: str
    query: str
    results_count: int
    key_findings: List[str]
    confidence: float

@dataclass
class ExaResponse:
    """Complete response from Exa tool"""
    query: str
    mode: str
    results: List[SearchResult]
    research_phases: Optional[List[ResearchPhase]] = None
    summary: Optional[str] = None
    confidence: Optional[float] = None
    total_tokens: int = 0
    cache_hit: bool = False
    execution_time: float = 0.0

class ExaResearchTool:
    """
    Consolidated Exa AI research tool following Anthropic's best practices.
    
    Key Design Principles:
    1. Single tool handles all search workflows
    2. Intelligent defaults and auto-detection
    3. Token optimization with detail levels
    4. Human-readable parameters
    5. Research mode for complex queries
    """
    
    def __init__(self, api_key: Optional[str] = None, cache_ttl: int = 3600):
        """
        Initialize the Exa research tool.
        
        Args:
            api_key: Exa API key (defaults to EXA_API_KEY env var)
            cache_ttl: Cache time-to-live in seconds (default: 1 hour)
        """
        self.api_key = api_key or os.getenv("EXA_API_KEY")
        if not self.api_key:
            raise ValueError("EXA_API_KEY environment variable not set")
        
        self.base_url = "https://api.exa.ai"
        self.cache_ttl = cache_ttl
        self.cache = {}
        self.session = requests.Session()
        self.session.headers.update({
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        })
        
        # Detail level configurations (tokens per result)
        self.detail_levels = {
            "minimal": 50,      # Key facts only
            "standard": 200,    # Balanced detail
            "comprehensive": 1000  # Full context
        }
    
    def _get_cache_key(self, query: str, mode: str, scope: Optional[SearchScope] = None) -> str:
        """Generate cache key for query"""
        scope_str = json.dumps(asdict(scope) if scope else {}, sort_keys=True)
        return hashlib.md5(f"{query}:{mode}:{scope_str}".encode()).hexdigest()
    
    def _is_cached(self, cache_key: str) -> Optional[ExaResponse]:
        """Check if result is cached and valid"""
        if cache_key in self.cache:
            cached_data, timestamp = self.cache[cache_key]
            if time.time() - timestamp < self.cache_ttl:
                cached_data.cache_hit = True
                return cached_data
            else:
                del self.cache[cache_key]
        return None
    
    def _cache_result(self, cache_key: str, result: ExaResponse):
        """Cache the result"""
        self.cache[cache_key] = (result, time.time())
    
    def _detect_search_mode(self, query: str) -> str:
        """
        Auto-detect search mode based on query characteristics.
        
        Returns:
            "similarity" for URL-based queries
            "research" for complex analytical queries
            "search" for general queries
        """
        # Check if query contains URLs
        url_pattern = r'https?://[^\s]+'
        if re.search(url_pattern, query):
            return "similarity"
        
        # Check for research indicators
        research_indicators = [
            "analyze", "compare", "evaluate", "research", "study", "investigate",
            "trends", "impact", "effects", "causes", "implications", "pros and cons"
        ]
        
        query_lower = query.lower()
        if any(indicator in query_lower for indicator in research_indicators):
            return "research"
        
        return "search"
    
    def _determine_result_count(self, query: str, mode: str) -> int:
        """Auto-determine appropriate result count"""
        if mode == "research":
            return 20  # More results for comprehensive research
        elif mode == "similarity":
            return 5   # Fewer results for similarity search
        else:
            # Simple heuristics for search mode
            if len(query.split()) > 10:
                return 15
            elif any(word in query.lower() for word in ["latest", "recent", "new"]):
                return 10
            else:
                return 8
    
    def _extract_entities(self, query: str) -> List[str]:
        """Extract key entities from query for research mode"""
        # Simple entity extraction - in production, use NER
        entities = []
        
        # Extract capitalized words (potential proper nouns)
        capitalized = re.findall(r'\b[A-Z][a-z]+\b', query)
        entities.extend(capitalized)
        
        # Extract quoted phrases
        quoted = re.findall(r'"([^"]+)"', query)
        entities.extend(quoted)
        
        # Extract technical terms
        tech_terms = re.findall(r'\b(?:AI|ML|API|GPT|LLM|NLP|CV|RL)\b', query, re.IGNORECASE)
        entities.extend(tech_terms)
        
        return list(set(entities))
    
    def _call_exa_api(self, endpoint: str, payload: Dict[str, Any]) -> Dict[str, Any]:
        """Make API call to Exa with error handling"""
        try:
            response = self.session.post(f"{self.base_url}/{endpoint}", json=payload)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logger.error(f"Exa API error: {e}")
            raise Exception(f"Failed to call Exa API: {str(e)}")
    
    def _search_exa(self, query: str, mode: str, num_results: int, 
                   scope: Optional[SearchScope] = None) -> List[SearchResult]:
        """Execute search using Exa API"""
        payload = {
            "query": query,
            "numResults": num_results,
            "type": "neural" if mode in ["search", "research"] else "keyword"
        }
        
        # Add scope filters if provided
        if scope:
            if scope.domains:
                payload["domains"] = scope.domains
            if scope.recency:
                payload["recency"] = scope.recency
            if scope.language:
                payload["language"] = scope.language
            if scope.country:
                payload["country"] = scope.country
            if scope.category:
                payload["category"] = scope.category
        
        # Choose appropriate endpoint
        if mode == "similarity":
            endpoint = "similarity"
        else:
            endpoint = "search"
        
        response_data = self._call_exa_api(endpoint, payload)
        
        # Parse results
        results = []
        for item in response_data.get("results", []):
            result = SearchResult(
                title=item.get("title", ""),
                url=item.get("url", ""),
                content=item.get("text", ""),
                published_date=item.get("publishedDate"),
                author=item.get("author"),
                domain=urlparse(item.get("url", "")).netloc,
                relevance_score=item.get("score")
            )
            results.append(result)
        
        return results
    
    def _get_content_details(self, results: List[SearchResult], 
                           detail_level: str) -> List[SearchResult]:
        """Get detailed content for results based on detail level"""
        if detail_level == "minimal":
            # Truncate content to key facts
            for result in results:
                # Extract first sentence or key phrases
                sentences = result.content.split('. ')
                result.content = sentences[0] + '.' if sentences else result.content[:100]
        elif detail_level == "comprehensive":
            # Get full content for each result
            for result in results:
                try:
                    # In production, you might call Exa's content API here
                    # For now, we'll use the existing content
                    pass
                except Exception as e:
                    logger.warning(f"Failed to get detailed content for {result.url}: {e}")
        
        return results
    
    def _conduct_research(self, query: str, scope: Optional[SearchScope] = None) -> tuple:
        """Conduct multi-phase research for complex queries"""
        phases = []
        all_results = []
        
        # Phase 1: Initial broad search
        phase1_query = query
        phase1_results = self._search_exa(phase1_query, "search", 10, scope)
        all_results.extend(phase1_results)
        
        phase1_findings = [r.title for r in phase1_results[:3]]
        phases.append(ResearchPhase(
            phase="Initial Search",
            query=phase1_query,
            results_count=len(phase1_results),
            key_findings=phase1_findings,
            confidence=0.7
        ))
        
        # Phase 2: Entity-based follow-up searches
        entities = self._extract_entities(query)
        if entities:
            for entity in entities[:2]:  # Limit to top 2 entities
                phase2_query = f"{entity} {query}"
                phase2_results = self._search_exa(phase2_query, "search", 5, scope)
                all_results.extend(phase2_results)
                
                phase2_findings = [r.title for r in phase2_results[:2]]
                phases.append(ResearchPhase(
                    phase=f"Entity Search: {entity}",
                    query=phase2_query,
                    results_count=len(phase2_results),
                    key_findings=phase2_findings,
                    confidence=0.6
                ))
        
        # Phase 3: Recent developments
        recent_query = f"recent {query}"
        recent_results = self._search_exa(recent_query, "search", 5, scope)
        all_results.extend(recent_results)
        
        recent_findings = [r.title for r in recent_results[:2]]
        phases.append(ResearchPhase(
            phase="Recent Developments",
            query=recent_query,
            results_count=len(recent_results),
            key_findings=recent_findings,
            confidence=0.8
        ))
        
        # Remove duplicates based on URL
        seen_urls = set()
        unique_results = []
        for result in all_results:
            if result.url not in seen_urls:
                seen_urls.add(result.url)
                unique_results.append(result)
        
        return unique_results, phases
    
    def _generate_summary(self, results: List[SearchResult], phases: Optional[List[ResearchPhase]] = None) -> str:
        """Generate summary of search results"""
        if not results:
            return "No results found for the given query."
        
        # Simple summary generation
        summary_parts = []
        
        if phases:
            summary_parts.append(f"Research conducted across {len(phases)} phases:")
            for phase in phases:
                summary_parts.append(f"- {phase.phase}: {phase.results_count} results")
        
        summary_parts.append(f"\nFound {len(results)} relevant sources:")
        
        # Group by domain for better organization
        domain_groups = {}
        for result in results[:10]:  # Limit to top 10
            domain = result.domain or "unknown"
            if domain not in domain_groups:
                domain_groups[domain] = []
            domain_groups[domain].append(result.title)
        
        for domain, titles in domain_groups.items():
            summary_parts.append(f"\n{domain}:")
            for title in titles[:3]:  # Top 3 per domain
                summary_parts.append(f"  - {title}")
        
        return "\n".join(summary_parts)
    
    def execute(self, 
                query: str,
                mode: Optional[str] = None,
                detail_level: str = "standard",
                scope: Optional[SearchScope] = None,
                num_results: Optional[int] = None) -> ExaResponse:
        """
        Execute search with intelligent defaults and optimizations.
        
        Args:
            query: Search query or URL
            mode: Search mode ("search", "research", "similarity", or None for auto-detect)
            detail_level: Detail level ("minimal", "standard", "comprehensive")
            scope: Search scope and filters
            num_results: Number of results (auto-determined if None)
        
        Returns:
            ExaResponse with results and metadata
        """
        start_time = time.time()
        
        # Auto-detect mode if not specified
        if mode is None:
            mode = self._detect_search_mode(query)
        
        # Auto-determine result count if not specified
        if num_results is None:
            num_results = self._determine_result_count(query, mode)
        
        # Check cache
        cache_key = self._get_cache_key(query, mode, scope)
        cached_result = self._is_cached(cache_key)
        if cached_result:
            logger.info(f"Cache hit for query: {query}")
            return cached_result
        
        logger.info(f"Executing {mode} search for: {query}")
        
        try:
            # Execute search based on mode
            if mode == "research":
                results, phases = self._conduct_research(query, scope)
            else:
                results = self._search_exa(query, mode, num_results, scope)
                phases = None
            
            # Apply detail level optimization
            results = self._get_content_details(results, detail_level)
            
            # Generate summary
            summary = self._generate_summary(results, phases)
            
            # Calculate confidence based on result quality
            confidence = min(0.9, 0.5 + (len(results) * 0.05) + (0.3 if phases else 0))
            
            # Calculate token usage
            total_tokens = sum(
                len(result.content.split()) for result in results
            ) + len(summary.split())
            
            # Create response
            response = ExaResponse(
                query=query,
                mode=mode,
                results=results,
                research_phases=phases,
                summary=summary,
                confidence=confidence,
                total_tokens=total_tokens,
                cache_hit=False,
                execution_time=time.time() - start_time
            )
            
            # Cache the result
            self._cache_result(cache_key, response)
            
            logger.info(f"Search completed: {len(results)} results, {total_tokens} tokens, {response.execution_time:.2f}s")
            
            return response
            
        except Exception as e:
            logger.error(f"Search failed: {e}")
            raise Exception(f"Search execution failed: {str(e)}")
    
    def clear_cache(self):
        """Clear the result cache"""
        self.cache.clear()
        logger.info("Cache cleared")
    
    def get_cache_stats(self) -> Dict[str, Any]:
        """Get cache statistics"""
        current_time = time.time()
        valid_entries = sum(1 for _, timestamp in self.cache.values() 
                          if current_time - timestamp < self.cache_ttl)
        
        return {
            "total_entries": len(self.cache),
            "valid_entries": valid_entries,
            "expired_entries": len(self.cache) - valid_entries,
            "cache_ttl": self.cache_ttl
        }

# Convenience functions for common use cases
def quick_search(query: str, detail_level: str = "standard") -> ExaResponse:
    """Quick search with minimal configuration"""
    tool = ExaResearchTool()
    return tool.execute(query, detail_level=detail_level)

def research_topic(topic: str, detail_level: str = "comprehensive") -> ExaResponse:
    """Conduct comprehensive research on a topic"""
    tool = ExaResearchTool()
    return tool.execute(topic, mode="research", detail_level=detail_level)

def find_similar_urls(url: str, num_results: int = 5) -> ExaResponse:
    """Find URLs similar to the given URL"""
    tool = ExaResearchTool()
    return tool.execute(url, mode="similarity", num_results=num_results)

def academic_search(query: str, detail_level: str = "comprehensive") -> ExaResponse:
    """Search academic sources"""
    scope = SearchScope(domains=["arxiv.org", "scholar.google.com"], recency="past_year")
    tool = ExaResearchTool()
    return tool.execute(query, scope=scope, detail_level=detail_level)

# Example usage
if __name__ == "__main__":
    # Initialize tool
    tool = ExaResearchTool()
    
    # Example searches
    print("=== Exa Research Tool Demo ===\n")
    
    # Simple search
    print("1. Simple Search:")
    result = tool.execute("latest AI breakthroughs", detail_level="standard")
    print(f"Found {len(result.results)} results")
    print(f"Summary: {result.summary[:200]}...\n")
    
    # Research mode
    print("2. Research Mode:")
    result = tool.execute("quantum computing applications in medicine", mode="research")
    print(f"Research phases: {len(result.research_phases or [])}")
    print(f"Total results: {len(result.results)}\n")
    
    # Academic search
    print("3. Academic Search:")
    scope = SearchScope(domains=["arxiv.org"], recency="past_year")
    result = tool.execute("transformer architecture improvements", scope=scope)
    print(f"Academic results: {len(result.results)}")
    
    # Cache stats
    print(f"\nCache stats: {tool.get_cache_stats()}")
