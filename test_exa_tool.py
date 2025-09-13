"""
Comprehensive test suite for Exa Research Tool
Tests all functionality including edge cases and error handling
"""

import os
import pytest
import time
from unittest.mock import Mock, patch, MagicMock
from exa_tool import (
    ExaResearchTool, SearchScope, SearchResult, ResearchPhase, ExaResponse,
    quick_search, research_topic, find_similar_urls, academic_search
)

class TestSearchScope:
    """Test SearchScope dataclass"""
    
    def test_search_scope_creation(self):
        """Test creating SearchScope with various parameters"""
        scope = SearchScope()
        assert scope.domains is None
        assert scope.recency is None
        
        scope = SearchScope(
            domains=["example.com", "test.org"],
            recency="past_week",
            language="en",
            country="US",
            category="academic"
        )
        assert scope.domains == ["example.com", "test.org"]
        assert scope.recency == "past_week"
        assert scope.language == "en"
        assert scope.country == "US"
        assert scope.category == "academic"

class TestSearchResult:
    """Test SearchResult dataclass"""
    
    def test_search_result_creation(self):
        """Test creating SearchResult with all fields"""
        result = SearchResult(
            title="Test Article",
            url="https://example.com/article",
            content="This is test content",
            published_date="2024-01-01",
            author="Test Author",
            domain="example.com",
            relevance_score=0.95
        )
        assert result.title == "Test Article"
        assert result.url == "https://example.com/article"
        assert result.content == "This is test content"
        assert result.published_date == "2024-01-01"
        assert result.author == "Test Author"
        assert result.domain == "example.com"
        assert result.relevance_score == 0.95

class TestExaResearchTool:
    """Test ExaResearchTool main functionality"""
    
    @pytest.fixture
    def mock_api_key(self):
        """Mock API key for testing"""
        return "test_api_key_12345"
    
    @pytest.fixture
    def tool(self, mock_api_key):
        """Create tool instance with mocked API key"""
        with patch.dict(os.environ, {"EXA_API_KEY": mock_api_key}):
            return ExaResearchTool()
    
    def test_tool_initialization_with_api_key(self, mock_api_key):
        """Test tool initialization with API key"""
        tool = ExaResearchTool(api_key=mock_api_key)
        assert tool.api_key == mock_api_key
        assert tool.base_url == "https://api.exa.ai"
        assert tool.cache_ttl == 3600
    
    def test_tool_initialization_with_env_var(self, mock_api_key):
        """Test tool initialization with environment variable"""
        with patch.dict(os.environ, {"EXA_API_KEY": mock_api_key}):
            tool = ExaResearchTool()
            assert tool.api_key == mock_api_key
    
    def test_tool_initialization_no_api_key(self):
        """Test tool initialization fails without API key"""
        with patch.dict(os.environ, {}, clear=True):
            with pytest.raises(ValueError, match="EXA_API_KEY environment variable not set"):
                ExaResearchTool()
    
    def test_cache_key_generation(self, tool):
        """Test cache key generation"""
        query = "test query"
        mode = "search"
        scope = SearchScope(domains=["example.com"])
        
        key1 = tool._get_cache_key(query, mode, scope)
        key2 = tool._get_cache_key(query, mode, scope)
        key3 = tool._get_cache_key(query, mode, None)
        
        assert key1 == key2  # Same inputs should produce same key
        assert key1 != key3  # Different scope should produce different key
    
    def test_cache_operations(self, tool):
        """Test cache storage and retrieval"""
        cache_key = "test_key"
        result = ExaResponse(
            query="test",
            mode="search",
            results=[],
            total_tokens=0
        )
        
        # Test caching
        tool._cache_result(cache_key, result)
        cached = tool._is_cached(cache_key)
        
        assert cached is not None
        assert cached.query == "test"
        assert cached.cache_hit is True
    
    def test_cache_expiration(self, tool):
        """Test cache expiration"""
        cache_key = "test_key"
        result = ExaResponse(
            query="test",
            mode="search",
            results=[],
            total_tokens=0
        )
        
        # Cache with very short TTL
        tool.cache_ttl = 0.1  # 100ms
        tool._cache_result(cache_key, result)
        
        # Should be cached immediately
        assert tool._is_cached(cache_key) is not None
        
        # Wait for expiration
        time.sleep(0.2)
        assert tool._is_cached(cache_key) is None
    
    def test_mode_detection(self, tool):
        """Test automatic mode detection"""
        # URL detection
        assert tool._detect_search_mode("https://example.com") == "similarity"
        assert tool._detect_search_mode("Check out http://test.org") == "similarity"
        
        # Research indicators
        assert tool._detect_search_mode("analyze the impact of AI") == "research"
        assert tool._detect_search_mode("compare different approaches") == "research"
        assert tool._detect_search_mode("research trends in ML") == "research"
        
        # Regular search
        assert tool._detect_search_mode("latest news") == "search"
        assert tool._detect_search_mode("what is python") == "search"
    
    def test_result_count_determination(self, tool):
        """Test automatic result count determination"""
        # Research mode
        assert tool._determine_result_count("analyze AI trends", "research") == 20
        
        # Similarity mode
        assert tool._determine_result_count("https://example.com", "similarity") == 5
        
        # Search mode - long query
        long_query = "this is a very long query with many words that should trigger more results"
        assert tool._determine_result_count(long_query, "search") == 15
        
        # Search mode - recent query
        assert tool._determine_result_count("latest AI news", "search") == 10
        
        # Search mode - normal query
        assert tool._determine_result_count("python tutorial", "search") == 8
    
    def test_entity_extraction(self, tool):
        """Test entity extraction from queries"""
        # Test capitalized words
        entities = tool._extract_entities("Python programming with Machine Learning")
        assert "Python" in entities
        assert "Machine" in entities
        assert "Learning" in entities
        
        # Test quoted phrases
        entities = tool._extract_entities('Research on "artificial intelligence" and "machine learning"')
        assert "artificial intelligence" in entities
        assert "machine learning" in entities
        
        # Test technical terms
        entities = tool._extract_entities("AI and ML APIs for NLP")
        assert "AI" in entities
        assert "ML" in entities
        assert "API" in entities
        assert "NLP" in entities
    
    @patch('exa_tool.requests.Session.post')
    def test_api_call_success(self, mock_post, tool):
        """Test successful API call"""
        mock_response = Mock()
        mock_response.json.return_value = {
            "results": [
                {
                    "title": "Test Article",
                    "url": "https://example.com",
                    "text": "Test content",
                    "publishedDate": "2024-01-01",
                    "author": "Test Author",
                    "score": 0.95
                }
            ]
        }
        mock_response.raise_for_status.return_value = None
        mock_post.return_value = mock_response
        
        results = tool._search_exa("test query", "search", 5)
        
        assert len(results) == 1
        assert results[0].title == "Test Article"
        assert results[0].url == "https://example.com"
        assert results[0].content == "Test content"
        assert results[0].published_date == "2024-01-01"
        assert results[0].author == "Test Author"
        assert results[0].relevance_score == 0.95
    
    @patch('exa_tool.requests.Session.post')
    def test_api_call_failure(self, mock_post, tool):
        """Test API call failure handling"""
        mock_post.side_effect = Exception("API Error")
        
        with pytest.raises(Exception, match="Failed to call Exa API"):
            tool._search_exa("test query", "search", 5)
    
    def test_content_detail_levels(self, tool):
        """Test content detail level processing"""
        results = [
            SearchResult(
                title="Test 1",
                url="https://example1.com",
                content="This is a very long article with lots of detailed information about the topic. It contains multiple sentences and paragraphs with comprehensive coverage of the subject matter."
            ),
            SearchResult(
                title="Test 2",
                url="https://example2.com",
                content="Short content."
            )
        ]
        
        # Test minimal detail level
        minimal_results = tool._get_content_details(results.copy(), "minimal")
        assert len(minimal_results[0].content.split('.')) <= 2  # Should be truncated
        
        # Test standard detail level (no change expected)
        standard_results = tool._get_content_details(results.copy(), "standard")
        assert standard_results[0].content == results[0].content
        
        # Test comprehensive detail level (no change expected in this implementation)
        comprehensive_results = tool._get_content_details(results.copy(), "comprehensive")
        assert comprehensive_results[0].content == results[0].content
    
    def test_research_conduct(self, tool):
        """Test research mode execution"""
        with patch.object(tool, '_search_exa') as mock_search:
            mock_search.side_effect = [
                [SearchResult("Phase 1", "url1", "content1")] * 10,
                [SearchResult("Phase 2", "url2", "content2")] * 5,
                [SearchResult("Phase 3", "url3", "content3")] * 5
            ]
            
            results, phases = tool._conduct_research("test research query")
            
            assert len(phases) == 3  # Initial + 2 entity phases + recent
            assert len(results) > 0
            assert phases[0].phase == "Initial Search"
            assert phases[0].results_count == 10
    
    def test_summary_generation(self, tool):
        """Test summary generation"""
        results = [
            SearchResult("Article 1", "https://example.com/1", "Content 1", domain="example.com"),
            SearchResult("Article 2", "https://example.com/2", "Content 2", domain="example.com"),
            SearchResult("Article 3", "https://test.org/1", "Content 3", domain="test.org")
        ]
        
        phases = [
            ResearchPhase("Phase 1", "query1", 5, ["finding1", "finding2"], 0.8),
            ResearchPhase("Phase 2", "query2", 3, ["finding3"], 0.7)
        ]
        
        summary = tool._generate_summary(results, phases)
        
        assert "Research conducted across 2 phases" in summary
        assert "Found 3 relevant sources" in summary
        assert "example.com:" in summary
        assert "test.org:" in summary
    
    @patch.object(ExaResearchTool, '_search_exa')
    def test_execute_simple_search(self, mock_search, tool):
        """Test execute method with simple search"""
        mock_search.return_value = [
            SearchResult("Test Article", "https://example.com", "Test content")
        ]
        
        result = tool.execute("test query", detail_level="standard")
        
        assert result.query == "test query"
        assert result.mode == "search"  # Auto-detected
        assert len(result.results) == 1
        assert result.results[0].title == "Test Article"
        assert result.confidence is not None
        assert result.total_tokens > 0
        assert result.execution_time > 0
    
    @patch.object(ExaResearchTool, '_conduct_research')
    def test_execute_research_mode(self, mock_research, tool):
        """Test execute method with research mode"""
        mock_results = [SearchResult("Research Article", "https://example.com", "Research content")]
        mock_phases = [ResearchPhase("Phase 1", "query", 5, ["finding"], 0.8)]
        mock_research.return_value = (mock_results, mock_phases)
        
        result = tool.execute("analyze AI trends", mode="research")
        
        assert result.mode == "research"
        assert result.research_phases is not None
        assert len(result.research_phases) == 1
        assert result.research_phases[0].phase == "Phase 1"
    
    def test_execute_with_scope(self, tool):
        """Test execute method with search scope"""
        scope = SearchScope(
            domains=["example.com"],
            recency="past_week",
            category="academic"
        )
        
        with patch.object(tool, '_search_exa') as mock_search:
            mock_search.return_value = []
            tool.execute("test query", scope=scope)
            
            # Verify scope was passed to search
            call_args = mock_search.call_args
            assert call_args[1]['scope'] == scope
    
    def test_cache_integration(self, tool):
        """Test cache integration in execute method"""
        with patch.object(tool, '_search_exa') as mock_search:
            mock_search.return_value = [SearchResult("Test", "https://example.com", "Content")]
            
            # First call should hit API
            result1 = tool.execute("test query")
            assert mock_search.call_count == 1
            assert not result1.cache_hit
            
            # Second call should hit cache
            result2 = tool.execute("test query")
            assert mock_search.call_count == 1  # No additional API call
            assert result2.cache_hit
    
    def test_clear_cache(self, tool):
        """Test cache clearing"""
        # Add something to cache
        tool._cache_result("test_key", ExaResponse("test", "search", [], total_tokens=0))
        assert len(tool.cache) == 1
        
        # Clear cache
        tool.clear_cache()
        assert len(tool.cache) == 0
    
    def test_cache_stats(self, tool):
        """Test cache statistics"""
        # Empty cache
        stats = tool.get_cache_stats()
        assert stats["total_entries"] == 0
        assert stats["valid_entries"] == 0
        
        # Add entries
        tool._cache_result("key1", ExaResponse("test1", "search", [], total_tokens=0))
        tool._cache_result("key2", ExaResponse("test2", "search", [], total_tokens=0))
        
        stats = tool.get_cache_stats()
        assert stats["total_entries"] == 2
        assert stats["valid_entries"] == 2

class TestConvenienceFunctions:
    """Test convenience functions"""
    
    @patch('exa_tool.ExaResearchTool')
    def test_quick_search(self, mock_tool_class):
        """Test quick_search convenience function"""
        mock_tool = Mock()
        mock_tool_class.return_value = mock_tool
        mock_tool.execute.return_value = ExaResponse("test", "search", [], total_tokens=0)
        
        result = quick_search("test query", "standard")
        
        mock_tool_class.assert_called_once()
        mock_tool.execute.assert_called_once_with("test query", detail_level="standard")
        assert result.query == "test"
    
    @patch('exa_tool.ExaResearchTool')
    def test_research_topic(self, mock_tool_class):
        """Test research_topic convenience function"""
        mock_tool = Mock()
        mock_tool_class.return_value = mock_tool
        mock_tool.execute.return_value = ExaResponse("test", "research", [], total_tokens=0)
        
        result = research_topic("AI trends", "comprehensive")
        
        mock_tool.execute.assert_called_once_with("AI trends", mode="research", detail_level="comprehensive")
        assert result.mode == "research"
    
    @patch('exa_tool.ExaResearchTool')
    def test_find_similar_urls(self, mock_tool_class):
        """Test find_similar_urls convenience function"""
        mock_tool = Mock()
        mock_tool_class.return_value = mock_tool
        mock_tool.execute.return_value = ExaResponse("https://example.com", "similarity", [], total_tokens=0)
        
        result = find_similar_urls("https://example.com", 5)
        
        mock_tool.execute.assert_called_once_with("https://example.com", mode="similarity", num_results=5)
        assert result.mode == "similarity"
    
    @patch('exa_tool.ExaResearchTool')
    def test_academic_search(self, mock_tool_class):
        """Test academic_search convenience function"""
        mock_tool = Mock()
        mock_tool_class.return_value = mock_tool
        mock_tool.execute.return_value = ExaResponse("test", "search", [], total_tokens=0)
        
        result = academic_search("machine learning", "comprehensive")
        
        # Check that scope was created correctly
        call_args = mock_tool.execute.call_args
        scope = call_args[1]['scope']
        assert scope.domains == ["arxiv.org", "scholar.google.com"]
        assert scope.recency == "past_year"
        assert call_args[1]['detail_level'] == "comprehensive"

class TestErrorHandling:
    """Test error handling and edge cases"""
    
    def test_invalid_detail_level(self):
        """Test handling of invalid detail level"""
        with patch.dict(os.environ, {"EXA_API_KEY": "test"}):
            tool = ExaResearchTool()
            
            # Should not raise error, just use the invalid level as-is
            with patch.object(tool, '_search_exa', return_value=[]):
                result = tool.execute("test", detail_level="invalid_level")
                assert result.query == "test"
    
    def test_empty_query(self):
        """Test handling of empty query"""
        with patch.dict(os.environ, {"EXA_API_KEY": "test"}):
            tool = ExaResearchTool()
            
            with patch.object(tool, '_search_exa', return_value=[]):
                result = tool.execute("")
                assert result.query == ""
                assert len(result.results) == 0
    
    def test_api_error_propagation(self):
        """Test that API errors are properly propagated"""
        with patch.dict(os.environ, {"EXA_API_KEY": "test"}):
            tool = ExaResearchTool()
            
            with patch.object(tool, '_search_exa', side_effect=Exception("API Error")):
                with pytest.raises(Exception, match="Search execution failed"):
                    tool.execute("test query")
    
    def test_research_mode_with_no_entities(self):
        """Test research mode when no entities are found"""
        with patch.dict(os.environ, {"EXA_API_KEY": "test"}):
            tool = ExaResearchTool()
            
            with patch.object(tool, '_search_exa') as mock_search:
                mock_search.return_value = []
                
                results, phases = tool._conduct_research("simple query")
                
                # Should still have initial search phase
                assert len(phases) >= 1
                assert phases[0].phase == "Initial Search"

# Performance tests
class TestPerformance:
    """Test performance characteristics"""
    
    @pytest.fixture
    def tool(self):
        with patch.dict(os.environ, {"EXA_API_KEY": "test"}):
            return ExaResearchTool()
    
    def test_cache_performance(self, tool):
        """Test that cache improves performance"""
        with patch.object(tool, '_search_exa') as mock_search:
            mock_search.return_value = [SearchResult("Test", "https://example.com", "Content")]
            
            # First call
            start_time = time.time()
            result1 = tool.execute("test query")
            first_call_time = time.time() - start_time
            
            # Second call (should be cached)
            start_time = time.time()
            result2 = tool.execute("test query")
            second_call_time = time.time() - start_time
            
            # Cached call should be much faster
            assert second_call_time < first_call_time
            assert result2.cache_hit is True
    
    def test_large_result_handling(self, tool):
        """Test handling of large result sets"""
        large_results = [
            SearchResult(f"Article {i}", f"https://example.com/{i}", f"Content {i}")
            for i in range(100)
        ]
        
        with patch.object(tool, '_search_exa', return_value=large_results):
            result = tool.execute("test query")
            
            assert len(result.results) == 100
            assert result.total_tokens > 0

if __name__ == "__main__":
    # Run tests
    pytest.main([__file__, "-v"])
