# Exa AI Research Tool

A production-ready Python implementation of an intelligent research tool using Exa's AI-powered search capabilities. This tool follows Anthropic's best practices for AI tool design, providing a consolidated, human-readable interface that's optimized for both AI agents and human users.

## 🎯 Key Features

- **Consolidated Functionality**: Single tool handles all search workflows (search, research, similarity)
- **Intelligent Defaults**: Auto-detects search modes and optimizes result counts
- **Token Optimization**: Three detail levels to control response size and cost
- **Research Mode**: Multi-phase research for complex analytical queries
- **Smart Caching**: Built-in caching with configurable TTL
- **Framework Agnostic**: Easy integration with any AI framework

## 🚀 Quick Start

### Installation

```bash
pip install requests
```

### Basic Usage

```python
from exa_tool import ExaResearchTool

# Initialize with your Exa API key
tool = ExaResearchTool()  # Uses EXA_API_KEY environment variable

# Simple search
result = tool.execute("latest AI breakthroughs")
print(f"Found {len(result.results)} results")
print(result.summary)

# Research mode for complex queries
result = tool.execute("analyze quantum computing in medicine", mode="research")
print(f"Research phases: {len(result.research_phases)}")
```

### Environment Setup

```bash
export EXA_API_KEY="your_exa_api_key_here"
```

## 📖 API Reference

### ExaResearchTool

The main tool class that provides all search functionality.

#### Constructor

```python
ExaResearchTool(api_key: Optional[str] = None, cache_ttl: int = 3600)
```

**Parameters:**
- `api_key`: Exa API key (defaults to `EXA_API_KEY` environment variable)
- `cache_ttl`: Cache time-to-live in seconds (default: 3600)

#### Main Method: execute()

```python
execute(
    query: str,
    mode: Optional[str] = None,
    detail_level: str = "standard",
    scope: Optional[SearchScope] = None,
    num_results: Optional[int] = None
) -> ExaResponse
```

**Parameters:**
- `query`: Search query or URL
- `mode`: Search mode ("search", "research", "similarity", or None for auto-detect)
- `detail_level`: Detail level ("minimal", "standard", "comprehensive")
- `scope`: Search scope and filters (see SearchScope)
- `num_results`: Number of results (auto-determined if None)

**Returns:** `ExaResponse` object with results and metadata

### SearchScope

Define search scope and filters for targeted searches.

```python
SearchScope(
    domains: Optional[List[str]] = None,
    recency: Optional[Literal["past_hour", "past_day", "past_week", "past_month", "past_year"]] = None,
    language: Optional[str] = None,
    country: Optional[str] = None,
    category: Optional[Literal["general", "news", "academic", "social", "forum"]] = None
)
```

### ExaResponse

Response object containing search results and metadata.

```python
@dataclass
class ExaResponse:
    query: str
    mode: str
    results: List[SearchResult]
    research_phases: Optional[List[ResearchPhase]] = None
    summary: Optional[str] = None
    confidence: Optional[float] = None
    total_tokens: int = 0
    cache_hit: bool = False
    execution_time: float = 0.0
```

## 🔧 Usage Examples

### 1. Simple Search

```python
from exa_tool import ExaResearchTool

tool = ExaResearchTool()

# Basic search
result = tool.execute("Python programming tutorials")
print(f"Found {len(result.results)} results")
for res in result.results[:3]:
    print(f"- {res.title}: {res.url}")

# Search with specific detail level
result = tool.execute("machine learning basics", detail_level="minimal")
print(f"Token count: {result.total_tokens}")
```

### 2. Research Mode

```python
# Complex analytical queries
result = tool.execute(
    "analyze the impact of AI on healthcare",
    mode="research",
    detail_level="comprehensive"
)

print(f"Research conducted in {len(result.research_phases)} phases:")
for phase in result.research_phases:
    print(f"- {phase.phase}: {phase.results_count} results (confidence: {phase.confidence:.2f})")

print(f"\nSummary: {result.summary}")
```

### 3. Similarity Search

```python
# Find similar content to a URL
result = tool.execute("https://example.com/article", mode="similarity")
print(f"Found {len(result.results)} similar articles")
```

### 4. Academic Search

```python
from exa_tool import SearchScope, academic_search

# Search academic sources
scope = SearchScope(
    domains=["arxiv.org", "scholar.google.com"],
    recency="past_year",
    category="academic"
)

result = tool.execute("transformer architecture improvements", scope=scope)
print(f"Academic results: {len(result.results)}")
```

### 5. Custom Scope and Filters

```python
# News search from specific sources
scope = SearchScope(
    domains=["reuters.com", "bbc.com", "cnn.com"],
    recency="past_week",
    category="news"
)

result = tool.execute("climate change news", scope=scope)
print(f"News results: {len(result.results)}")
```

## 🎛️ Detail Levels

The tool provides three detail levels to optimize token usage:

### Minimal (50 tokens per result)
- Key facts only
- First sentence or key phrases
- Best for: Quick facts, summaries

### Standard (200 tokens per result)
- Balanced detail
- Full content as returned by API
- Best for: General research, most use cases

### Comprehensive (1000 tokens per result)
- Full context and details
- Enhanced content retrieval
- Best for: Deep research, analysis

## 🔍 Search Modes

### Auto-Detection
The tool automatically detects the appropriate search mode:

- **URL Detection**: Queries containing URLs → similarity mode
- **Research Indicators**: Keywords like "analyze", "compare", "research" → research mode
- **Default**: General queries → search mode

### Manual Mode Selection

```python
# Force specific modes
result = tool.execute("AI trends", mode="search")      # General search
result = tool.execute("AI trends", mode="research")    # Research mode
result = tool.execute("https://example.com", mode="similarity")  # Similarity
```

## 🧠 Research Mode Details

Research mode conducts multi-phase analysis:

1. **Initial Search**: Broad search with the original query
2. **Entity Searches**: Follow-up searches for key entities found in the query
3. **Recent Developments**: Search for recent updates on the topic

Each phase includes:
- Query used
- Number of results found
- Key findings extracted
- Confidence score

## ⚡ Performance Features

### Caching
- Automatic result caching with configurable TTL
- Cache hit detection in responses
- Cache statistics and management

```python
# Check cache stats
stats = tool.get_cache_stats()
print(f"Cache entries: {stats['valid_entries']}")

# Clear cache
tool.clear_cache()
```

### Token Optimization
- Smart result count determination
- Content truncation based on detail level
- Progressive information disclosure

## 🔌 Framework Integration

### Claude/Anthropic

```python
from exa_tool import ExaResearchTool

def claude_tool_definition():
    return {
        "name": "exa_research",
        "description": "Search and research using Exa AI",
        "parameters": {
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Search query"},
                "detail_level": {"type": "string", "enum": ["minimal", "standard", "comprehensive"]},
                "mode": {"type": "string", "enum": ["search", "research", "similarity"]}
            },
            "required": ["query"]
        }
    }

def claude_tool_executor(query, detail_level="standard", mode=None):
    tool = ExaResearchTool()
    result = tool.execute(query, mode=mode, detail_level=detail_level)
    return {
        "summary": result.summary,
        "results": [{"title": r.title, "url": r.url, "content": r.content} for r in result.results],
        "confidence": result.confidence
    }
```

### OpenAI GPT

```python
import openai
from exa_tool import ExaResearchTool

def openai_tool_definition():
    return {
        "type": "function",
        "function": {
            "name": "exa_research",
            "description": "Search and research using Exa AI",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "description": "Search query"},
                    "detail_level": {"type": "string", "enum": ["minimal", "standard", "comprehensive"]}
                },
                "required": ["query"]
            }
        }
    }

def openai_tool_executor(query, detail_level="standard"):
    tool = ExaResearchTool()
    result = tool.execute(query, detail_level=detail_level)
    return f"Found {len(result.results)} results: {result.summary}"
```

### Portkey AI

```python
from portkey_ai import Portkey
from exa_tool import ExaResearchTool

class PortkeyExaIntegration:
    def __init__(self, portkey_api_key: str, exa_api_key: str):
        self.portkey = Portkey(api_key=portkey_api_key)
        self.exa_tool = ExaResearchTool(api_key=exa_api_key)
    
    def research_with_llm(self, query: str, detail_level: str = "standard") -> dict:
        # Conduct Exa research
        exa_result = self.exa_tool.execute(query, detail_level=detail_level)
        
        # Analyze with LLM
        context = self._prepare_context_for_llm(exa_result)
        response = self.portkey.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": f"Analyze: {context}"}]
        )
        
        return {
            "exa_results": exa_result,
            "llm_analysis": response.choices[0].message.content
        }
```

## 🧪 Testing

Run the comprehensive test suite:

```bash
pip install pytest
pytest test_exa_tool.py -v
```

The test suite includes:
- Unit tests for all components
- Integration tests for API calls
- Error handling tests
- Performance tests
- Cache functionality tests

## 📊 Best Practices

### 1. Token Management
- Use `minimal` detail level for simple facts
- Use `standard` for most research tasks
- Use `comprehensive` only for deep analysis

### 2. Query Optimization
- Be specific in your queries
- Use research mode for analytical tasks
- Leverage scope filters for targeted searches

### 3. Caching Strategy
- Set appropriate cache TTL based on data freshness needs
- Monitor cache hit rates
- Clear cache when needed

### 4. Error Handling
```python
try:
    result = tool.execute("your query")
    if result.results:
        # Process results
        pass
    else:
        print("No results found")
except Exception as e:
    print(f"Search failed: {e}")
```

## 🔧 Configuration

### Environment Variables
- `EXA_API_KEY`: Your Exa API key (required)

### Tool Configuration
```python
tool = ExaResearchTool(
    api_key="your_key",  # Optional if EXA_API_KEY is set
    cache_ttl=7200       # 2 hours cache
)
```

## 📈 Performance Metrics

The tool provides detailed performance metrics:

```python
result = tool.execute("your query")
print(f"Execution time: {result.execution_time:.2f}s")
print(f"Total tokens: {result.total_tokens}")
print(f"Cache hit: {result.cache_hit}")
print(f"Confidence: {result.confidence:.2f}")
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Ensure all tests pass
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- Built following [Anthropic's AI tool design best practices](https://www.anthropic.com/news/ai-tool-use-best-practices)
- Powered by [Exa AI](https://exa.ai) search capabilities
- Inspired by the principles of human-readable AI tool design
