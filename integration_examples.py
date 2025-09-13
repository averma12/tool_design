"""
Integration Examples for Exa Research Tool
Shows how to integrate with various AI frameworks and platforms
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from exa_tool import ExaResearchTool, SearchScope, ExaResponse

# ============================================================================
# Claude/Anthropic Integration
# ============================================================================

class ClaudeExaIntegration:
    """Integration with Claude/Anthropic API"""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.exa_tool = ExaResearchTool()
    
    def get_tool_definition(self) -> Dict[str, Any]:
        """Get Claude tool definition for Exa research"""
        return {
            "name": "exa_research",
            "description": "Search and research using Exa AI. Use this for finding current information, conducting research, or analyzing topics.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "The search query or research topic"
                    },
                    "mode": {
                        "type": "string",
                        "enum": ["search", "research", "similarity"],
                        "description": "Search mode: 'search' for general queries, 'research' for analytical tasks, 'similarity' for finding similar content to URLs"
                    },
                    "detail_level": {
                        "type": "string",
                        "enum": ["minimal", "standard", "comprehensive"],
                        "description": "Detail level: 'minimal' for quick facts, 'standard' for balanced detail, 'comprehensive' for deep analysis"
                    },
                    "domains": {
                        "type": "array",
                        "items": {"type": "string"},
                        "description": "Specific domains to search (e.g., ['arxiv.org', 'github.com'])"
                    },
                    "recency": {
                        "type": "string",
                        "enum": ["past_hour", "past_day", "past_week", "past_month", "past_year"],
                        "description": "Time filter for results"
                    },
                    "category": {
                        "type": "string",
                        "enum": ["general", "news", "academic", "social", "forum"],
                        "description": "Content category filter"
                    }
                },
                "required": ["query"]
            }
        }
    
    def execute_tool(self, **kwargs) -> Dict[str, Any]:
        """Execute the Exa research tool"""
        try:
            # Extract parameters
            query = kwargs["query"]
            mode = kwargs.get("mode")
            detail_level = kwargs.get("detail_level", "standard")
            
            # Create scope if filters provided
            scope = None
            if any(kwargs.get(key) for key in ["domains", "recency", "category"]):
                scope = SearchScope(
                    domains=kwargs.get("domains"),
                    recency=kwargs.get("recency"),
                    category=kwargs.get("category")
                )
            
            # Execute search
            result = self.exa_tool.execute(
                query=query,
                mode=mode,
                detail_level=detail_level,
                scope=scope
            )
            
            # Format response for Claude
            return {
                "success": True,
                "query": result.query,
                "mode": result.mode,
                "results_count": len(result.results),
                "summary": result.summary,
                "confidence": result.confidence,
                "execution_time": result.execution_time,
                "cache_hit": result.cache_hit,
                "results": [
                    {
                        "title": r.title,
                        "url": r.url,
                        "content": r.content[:500] + "..." if len(r.content) > 500 else r.content,
                        "domain": r.domain,
                        "published_date": r.published_date,
                        "relevance_score": r.relevance_score
                    }
                    for r in result.results[:10]  # Limit to top 10 for response size
                ],
                "research_phases": [
                    {
                        "phase": p.phase,
                        "query": p.query,
                        "results_count": p.results_count,
                        "key_findings": p.key_findings,
                        "confidence": p.confidence
                    }
                    for p in (result.research_phases or [])
                ] if result.research_phases else None
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "query": kwargs.get("query", "unknown")
            }

# ============================================================================
# OpenAI GPT Integration
# ============================================================================

class OpenAIExaIntegration:
    """Integration with OpenAI GPT API"""
    
    def __init__(self, openai_api_key: str, exa_api_key: str):
        self.openai_api_key = openai_api_key
        self.exa_tool = ExaResearchTool(api_key=exa_api_key)
    
    def get_function_definition(self) -> Dict[str, Any]:
        """Get OpenAI function definition for Exa research"""
        return {
            "type": "function",
            "function": {
                "name": "exa_research",
                "description": "Search and research using Exa AI for finding current information and conducting research",
                "parameters": {
                    "type": "object",
                    "properties": {
                        "query": {
                            "type": "string",
                            "description": "The search query or research topic"
                        },
                        "detail_level": {
                            "type": "string",
                            "enum": ["minimal", "standard", "comprehensive"],
                            "description": "Level of detail in results"
                        },
                        "mode": {
                            "type": "string",
                            "enum": ["search", "research", "similarity"],
                            "description": "Type of search to perform"
                        }
                    },
                    "required": ["query"]
                }
            }
        }
    
    def execute_function(self, query: str, detail_level: str = "standard", mode: str = None) -> str:
        """Execute the Exa research function"""
        try:
            result = self.exa_tool.execute(
                query=query,
                mode=mode,
                detail_level=detail_level
            )
            
            # Format as readable string for GPT
            response_parts = [
                f"🔍 **Search Results for: {result.query}**",
                f"Mode: {result.mode} | Results: {len(result.results)} | Confidence: {result.confidence:.2f}",
                f"Execution time: {result.execution_time:.2f}s | Cache hit: {result.cache_hit}",
                ""
            ]
            
            if result.summary:
                response_parts.append(f"**Summary:**\n{result.summary}\n")
            
            if result.research_phases:
                response_parts.append("**Research Phases:**")
                for phase in result.research_phases:
                    response_parts.append(f"- {phase.phase}: {phase.results_count} results (confidence: {phase.confidence:.2f})")
                response_parts.append("")
            
            response_parts.append("**Top Results:**")
            for i, res in enumerate(result.results[:5], 1):
                response_parts.append(f"{i}. **{res.title}**")
                response_parts.append(f"   URL: {res.url}")
                if res.domain:
                    response_parts.append(f"   Domain: {res.domain}")
                if res.published_date:
                    response_parts.append(f"   Published: {res.published_date}")
                response_parts.append(f"   Content: {res.content[:200]}...")
                response_parts.append("")
            
            return "\n".join(response_parts)
            
        except Exception as e:
            return f"❌ Search failed: {str(e)}"

# ============================================================================
# Portkey AI Integration
# ============================================================================

try:
    from portkey_ai import Portkey
    from typing import Dict, Any, List, Optional
    
    class PortkeyExaIntegration:
        """Portkey AI integration for Exa research with LLM capabilities"""
        
        def __init__(self, portkey_api_key: str, exa_api_key: str, model: str = "gpt-3.5-turbo"):
            """
            Initialize Portkey integration
            
            Args:
                portkey_api_key: Your Portkey API key
                exa_api_key: Your Exa API key
                model: LLM model to use (default: gpt-3.5-turbo)
            """
            self.portkey = Portkey(api_key=portkey_api_key)
            self.exa_tool = ExaResearchTool(api_key=exa_api_key)
            self.model = model
        
        def research_with_llm(self, query: str, detail_level: str = "standard", 
                            mode: str = None, use_llm_analysis: bool = True) -> Dict[str, Any]:
            """
            Conduct research using Exa and optionally analyze with LLM
            
            Args:
                query: Research query
                detail_level: Detail level for Exa search
                mode: Search mode for Exa
                use_llm_analysis: Whether to use LLM for analysis
            
            Returns:
                Dictionary with research results and optional LLM analysis
            """
            try:
                # Conduct Exa research
                exa_result = self.exa_tool.execute(
                    query=query,
                    mode=mode,
                    detail_level=detail_level
                )
                
                response = {
                    "success": True,
                    "query": exa_result.query,
                    "mode": exa_result.mode,
                    "results_count": len(exa_result.results),
                    "summary": exa_result.summary,
                    "confidence": exa_result.confidence,
                    "execution_time": exa_result.execution_time,
                    "cache_hit": exa_result.cache_hit,
                    "results": [
                        {
                            "title": r.title,
                            "url": r.url,
                            "content": r.content,
                            "domain": r.domain,
                            "published_date": r.published_date,
                            "relevance_score": r.relevance_score
                        }
                        for r in exa_result.results
                    ],
                    "research_phases": [
                        {
                            "phase": p.phase,
                            "query": p.query,
                            "results_count": p.results_count,
                            "key_findings": p.key_findings,
                            "confidence": p.confidence
                        }
                        for p in (exa_result.research_phases or [])
                    ] if exa_result.research_phases else None
                }
                
                # Add LLM analysis if requested
                if use_llm_analysis and exa_result.results:
                    llm_analysis = self._analyze_with_llm(query, exa_result)
                    response["llm_analysis"] = llm_analysis
                
                return response
                
            except Exception as e:
                return {
                    "success": False,
                    "error": str(e),
                    "query": query
                }
        
        def _analyze_with_llm(self, query: str, exa_result: ExaResponse) -> Dict[str, Any]:
            """Analyze Exa results using LLM"""
            try:
                # Prepare context for LLM
                context = self._prepare_context_for_llm(exa_result)
                
                # Create analysis prompt
                prompt = f"""
                Based on the following research results for the query "{query}", provide a comprehensive analysis:
                
                {context}
                
                Please provide:
                1. Key insights and findings
                2. Trends and patterns identified
                3. Important implications
                4. Recommendations or next steps
                5. Confidence assessment of the findings
                
                Format your response as a structured analysis.
                """
                
                # Call LLM through Portkey
                response = self.portkey.chat.completions.create(
                    model=self.model,
                    messages=[{"role": "user", "content": prompt}],
                    max_tokens=1000,
                    temperature=0.3
                )
                
                return {
                    "analysis": response.choices[0].message.content,
                    "model_used": self.model,
                    "tokens_used": response.usage.total_tokens if hasattr(response, 'usage') else None
                }
                
            except Exception as e:
                return {
                    "error": f"LLM analysis failed: {str(e)}",
                    "model_used": self.model
                }
        
        def _prepare_context_for_llm(self, exa_result: ExaResponse) -> str:
            """Prepare Exa results context for LLM analysis"""
            context_parts = []
            
            if exa_result.summary:
                context_parts.append(f"Summary: {exa_result.summary}")
            
            context_parts.append(f"\nFound {len(exa_result.results)} results with {exa_result.confidence:.2f} confidence:")
            
            for i, result in enumerate(exa_result.results[:10], 1):  # Limit to top 10
                context_parts.append(f"\n{i}. {result.title}")
                context_parts.append(f"   URL: {result.url}")
                if result.domain:
                    context_parts.append(f"   Domain: {result.domain}")
                if result.published_date:
                    context_parts.append(f"   Published: {result.published_date}")
                context_parts.append(f"   Content: {result.content[:300]}...")
            
            if exa_result.research_phases:
                context_parts.append(f"\nResearch conducted in {len(exa_result.research_phases)} phases:")
                for phase in exa_result.research_phases:
                    context_parts.append(f"- {phase.phase}: {phase.results_count} results")
            
            return "\n".join(context_parts)
        
        def generate_research_report(self, query: str, detail_level: str = "comprehensive") -> str:
            """Generate a comprehensive research report using Exa + LLM"""
            try:
                # Conduct comprehensive research
                result = self.research_with_llm(
                    query=query,
                    detail_level=detail_level,
                    mode="research",
                    use_llm_analysis=True
                )
                
                if not result["success"]:
                    return f"Research failed: {result.get('error', 'Unknown error')}"
                
                # Generate report
                report_parts = [
                    f"# Research Report: {query}",
                    f"Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                    f"Research Mode: {result['mode']}",
                    f"Results Found: {result['results_count']}",
                    f"Confidence: {result['confidence']:.2f}",
                    f"Execution Time: {result['execution_time']:.2f}s",
                    "",
                    "## Executive Summary",
                    result['summary'] or "No summary available",
                    ""
                ]
                
                # Add LLM analysis if available
                if "llm_analysis" in result and "analysis" in result["llm_analysis"]:
                    report_parts.extend([
                        "## AI Analysis",
                        result["llm_analysis"]["analysis"],
                        ""
                    ])
                
                # Add detailed results
                report_parts.extend([
                    "## Detailed Results",
                    ""
                ])
                
                for i, res in enumerate(result["results"][:5], 1):
                    report_parts.extend([
                        f"### {i}. {res['title']}",
                        f"**URL:** {res['url']}",
                        f"**Domain:** {res['domain'] or 'Unknown'}",
                        f"**Published:** {res['published_date'] or 'Unknown'}",
                        f"**Relevance:** {res['relevance_score'] or 'N/A'}",
                        "",
                        f"**Content:**",
                        res['content'][:500] + "..." if len(res['content']) > 500 else res['content'],
                        ""
                    ])
                
                return "\n".join(report_parts)
                
            except Exception as e:
                return f"Report generation failed: {str(e)}"
        
        def chat_with_research(self, message: str, conversation_history: List[Dict] = None) -> str:
            """Chat interface that can conduct research and provide responses"""
            try:
                # Check if message requires research
                research_keywords = ["research", "find", "search", "analyze", "investigate", "look up", "what is", "tell me about"]
                needs_research = any(keyword in message.lower() for keyword in research_keywords)
                
                if needs_research:
                    # Extract research query from message
                    research_query = self._extract_research_query(message)
                    
                    # Conduct research
                    research_result = self.research_with_llm(
                        query=research_query,
                        detail_level="standard",
                        use_llm_analysis=True
                    )
                    
                    if research_result["success"]:
                        # Create response with research
                        context = f"Based on my research: {research_result['summary']}"
                        if "llm_analysis" in research_result:
                            context += f"\n\nAnalysis: {research_result['llm_analysis']['analysis']}"
                    else:
                        context = "I encountered an error while researching. Let me try to help with what I know."
                else:
                    context = "I'm here to help! I can conduct research on topics you're interested in."
                
                # Generate response using LLM
                messages = [{"role": "system", "content": "You are a helpful AI assistant that can conduct research using Exa AI. Provide helpful, accurate responses based on the context provided."}]
                
                if conversation_history:
                    messages.extend(conversation_history[-5:])  # Keep last 5 messages
                
                messages.append({"role": "user", "content": f"Context: {context}\n\nUser message: {message}"})
                
                response = self.portkey.chat.completions.create(
                    model=self.model,
                    messages=messages,
                    max_tokens=500,
                    temperature=0.7
                )
                
                return response.choices[0].message.content
                
            except Exception as e:
                return f"I apologize, but I encountered an error: {str(e)}"
        
        def _extract_research_query(self, message: str) -> str:
            """Extract research query from user message"""
            # Simple extraction - in production, use more sophisticated NLP
            message_lower = message.lower()
            
            # Remove common question words and phrases
            question_words = ["what is", "tell me about", "can you find", "search for", "research", "analyze", "investigate"]
            
            for word in question_words:
                if word in message_lower:
                    return message.replace(word, "").strip()
            
            return message.strip()

except ImportError:
    print("Portkey AI not available. Install with: pip install portkey-ai")

# ============================================================================
# Custom AI Agent Integration
# ============================================================================

class CustomAIAgent:
    """Example custom AI agent using Exa research tool"""
    
    def __init__(self, exa_api_key: str):
        self.exa_tool = ExaResearchTool(api_key=exa_api_key)
        self.conversation_history = []
    
    def add_tool(self, tool_name: str, tool_function):
        """Add a tool to the agent"""
        setattr(self, tool_name, tool_function)
    
    def research_topic(self, topic: str, depth: str = "standard") -> str:
        """Research a topic using Exa"""
        try:
            result = self.exa_tool.execute(
                query=topic,
                mode="research" if depth == "deep" else "search",
                detail_level=depth
            )
            
            response = f"Research on '{topic}':\n"
            response += f"Found {len(result.results)} sources with {result.confidence:.2f} confidence\n\n"
            
            if result.research_phases:
                response += "Research conducted in phases:\n"
                for phase in result.research_phases:
                    response += f"- {phase.phase}: {phase.results_count} results\n"
                response += "\n"
            
            response += f"Summary: {result.summary}\n\n"
            
            response += "Key Sources:\n"
            for i, res in enumerate(result.results[:3], 1):
                response += f"{i}. {res.title} ({res.domain})\n   {res.url}\n"
            
            return response
            
        except Exception as e:
            return f"Research failed: {str(e)}"
    
    def find_similar_content(self, url: str) -> str:
        """Find content similar to a given URL"""
        try:
            result = self.exa_tool.execute(url, mode="similarity")
            
            response = f"Similar content to {url}:\n"
            response += f"Found {len(result.results)} similar articles\n\n"
            
            for i, res in enumerate(result.results, 1):
                response += f"{i}. {res.title}\n   {res.url}\n   Relevance: {res.relevance_score:.2f}\n\n"
            
            return response
            
        except Exception as e:
            return f"Similarity search failed: {str(e)}"
    
    def process_user_query(self, query: str) -> str:
        """Process user query and determine appropriate action"""
        query_lower = query.lower()
        
        if "research" in query_lower or "analyze" in query_lower:
            return self.research_topic(query)
        elif "similar" in query_lower and ("http" in query or "www" in query):
            # Extract URL from query
            import re
            url_match = re.search(r'https?://[^\s]+', query)
            if url_match:
                return self.find_similar_content(url_match.group())
        
        # Default to general search
        try:
            result = self.exa_tool.execute(query)
            return f"Search results for '{query}':\n{result.summary}"
        except Exception as e:
            return f"Search failed: {str(e)}"

# ============================================================================
# Streamlit Web App Integration
# ============================================================================

try:
    import streamlit as st
    
    def create_streamlit_app():
        """Create a Streamlit web app for Exa research"""
        
        st.set_page_config(
            page_title="Exa Research Tool",
            page_icon="🔍",
            layout="wide"
        )
        
        st.title("🔍 Exa AI Research Tool")
        st.markdown("Search and research using Exa's AI-powered search capabilities")
        
        # Sidebar for configuration
        with st.sidebar:
            st.header("Configuration")
            
            # API Key input
            api_key = st.text_input(
                "Exa API Key",
                type="password",
                help="Enter your Exa API key"
            )
            
            if not api_key:
                st.error("Please enter your Exa API key")
                st.stop()
            
            # Search options
            st.subheader("Search Options")
            
            mode = st.selectbox(
                "Search Mode",
                ["auto", "search", "research", "similarity"],
                help="Auto will detect the best mode based on your query"
            )
            
            detail_level = st.selectbox(
                "Detail Level",
                ["minimal", "standard", "comprehensive"],
                help="Controls the amount of detail in results"
            )
            
            # Scope options
            st.subheader("Search Scope")
            
            domains = st.text_input(
                "Domains (comma-separated)",
                help="e.g., arxiv.org,github.com"
            )
            
            recency = st.selectbox(
                "Time Filter",
                ["none", "past_hour", "past_day", "past_week", "past_month", "past_year"]
            )
            
            category = st.selectbox(
                "Content Category",
                ["none", "general", "news", "academic", "social", "forum"]
            )
        
        # Main search interface
        col1, col2 = st.columns([3, 1])
        
        with col1:
            query = st.text_input(
                "Search Query",
                placeholder="Enter your search query or paste a URL...",
                help="Enter a search query or paste a URL for similarity search"
            )
        
        with col2:
            search_button = st.button("🔍 Search", type="primary")
        
        if search_button and query:
            try:
                # Initialize tool
                tool = ExaResearchTool(api_key=api_key)
                
                # Create scope
                scope = None
                if domains or recency != "none" or category != "none":
                    scope = SearchScope(
                        domains=domains.split(",") if domains else None,
                        recency=recency if recency != "none" else None,
                        category=category if category != "none" else None
                    )
                
                # Execute search
                with st.spinner("Searching..."):
                    result = tool.execute(
                        query=query,
                        mode=None if mode == "auto" else mode,
                        detail_level=detail_level,
                        scope=scope
                    )
                
                # Display results
                st.success(f"Found {len(result.results)} results in {result.execution_time:.2f}s")
                
                # Summary
                if result.summary:
                    st.subheader("📋 Summary")
                    st.write(result.summary)
                
                # Research phases
                if result.research_phases:
                    st.subheader("🔬 Research Phases")
                    for phase in result.research_phases:
                        with st.expander(f"{phase.phase} ({phase.results_count} results)"):
                            st.write(f"**Query:** {phase.query}")
                            st.write(f"**Confidence:** {phase.confidence:.2f}")
                            st.write("**Key Findings:**")
                            for finding in phase.key_findings:
                                st.write(f"- {finding}")
                
                # Results
                st.subheader("📄 Results")
                
                for i, res in enumerate(result.results, 1):
                    with st.expander(f"{i}. {res.title}"):
                        col1, col2 = st.columns([3, 1])
                        
                        with col1:
                            st.write(f"**URL:** {res.url}")
                            if res.domain:
                                st.write(f"**Domain:** {res.domain}")
                            if res.published_date:
                                st.write(f"**Published:** {res.published_date}")
                            if res.author:
                                st.write(f"**Author:** {res.author}")
                        
                        with col2:
                            if res.relevance_score:
                                st.metric("Relevance", f"{res.relevance_score:.2f}")
                        
                        st.write("**Content:**")
                        st.write(res.content)
                
                # Metadata
                with st.expander("📊 Search Metadata"):
                    col1, col2, col3 = st.columns(3)
                    
                    with col1:
                        st.metric("Mode", result.mode)
                        st.metric("Confidence", f"{result.confidence:.2f}")
                    
                    with col2:
                        st.metric("Total Tokens", result.total_tokens)
                        st.metric("Cache Hit", "Yes" if result.cache_hit else "No")
                    
                    with col3:
                        st.metric("Execution Time", f"{result.execution_time:.2f}s")
                        st.metric("Results Count", len(result.results))
            
            except Exception as e:
                st.error(f"Search failed: {str(e)}")
        
        # Footer
        st.markdown("---")
        st.markdown("Built with [Exa AI](https://exa.ai) and [Streamlit](https://streamlit.io)")

except ImportError:
    print("Streamlit not available. Install with: pip install streamlit")

# ============================================================================
# FastAPI Integration
# ============================================================================

try:
    from fastapi import FastAPI, HTTPException
    from pydantic import BaseModel
    from typing import Optional, List
    
    app = FastAPI(title="Exa Research API", version="1.0.0")
    
    class SearchRequest(BaseModel):
        query: str
        mode: Optional[str] = None
        detail_level: str = "standard"
        domains: Optional[List[str]] = None
        recency: Optional[str] = None
        category: Optional[str] = None
    
    class SearchResponse(BaseModel):
        success: bool
        query: str
        mode: str
        results_count: int
        summary: str
        confidence: float
        execution_time: float
        cache_hit: bool
        results: List[dict]
        research_phases: Optional[List[dict]] = None
        error: Optional[str] = None
    
    @app.post("/search", response_model=SearchResponse)
    async def search(request: SearchRequest):
        """Search endpoint"""
        try:
            # Initialize tool
            exa_api_key = os.getenv("EXA_API_KEY")
            if not exa_api_key:
                raise HTTPException(status_code=500, detail="EXA_API_KEY not configured")
            
            tool = ExaResearchTool(api_key=exa_api_key)
            
            # Create scope
            scope = None
            if request.domains or request.recency or request.category:
                scope = SearchScope(
                    domains=request.domains,
                    recency=request.recency,
                    category=request.category
                )
            
            # Execute search
            result = tool.execute(
                query=request.query,
                mode=request.mode,
                detail_level=request.detail_level,
                scope=scope
            )
            
            # Format response
            return SearchResponse(
                success=True,
                query=result.query,
                mode=result.mode,
                results_count=len(result.results),
                summary=result.summary or "",
                confidence=result.confidence or 0.0,
                execution_time=result.execution_time,
                cache_hit=result.cache_hit,
                results=[
                    {
                        "title": r.title,
                        "url": r.url,
                        "content": r.content,
                        "domain": r.domain,
                        "published_date": r.published_date,
                        "author": r.author,
                        "relevance_score": r.relevance_score
                    }
                    for r in result.results
                ],
                research_phases=[
                    {
                        "phase": p.phase,
                        "query": p.query,
                        "results_count": p.results_count,
                        "key_findings": p.key_findings,
                        "confidence": p.confidence
                    }
                    for p in (result.research_phases or [])
                ]
            )
            
        except Exception as e:
            return SearchResponse(
                success=False,
                query=request.query,
                mode="unknown",
                results_count=0,
                summary="",
                confidence=0.0,
                execution_time=0.0,
                cache_hit=False,
                results=[],
                error=str(e)
            )
    
    @app.get("/health")
    async def health_check():
        """Health check endpoint"""
        return {"status": "healthy", "service": "exa-research-api"}

except ImportError:
    print("FastAPI not available. Install with: pip install fastapi uvicorn")

# ============================================================================
# Example Usage
# ============================================================================

def main():
    """Example usage of all integrations"""
    
    # Check if API key is available
    api_key = os.getenv("EXA_API_KEY")
    if not api_key:
        print("Please set EXA_API_KEY environment variable")
        return
    
    print("=== Exa Research Tool Integration Examples ===\n")
    
    # 1. Claude Integration
    print("1. Claude Integration:")
    claude_integration = ClaudeExaIntegration(api_key)
    tool_def = claude_integration.get_tool_definition()
    print(f"Tool definition: {json.dumps(tool_def, indent=2)}\n")
    
    # 2. OpenAI Integration
    print("2. OpenAI Integration:")
    openai_integration = OpenAIExaIntegration("openai_key", api_key)
    function_def = openai_integration.get_function_definition()
    print(f"Function definition: {json.dumps(function_def, indent=2)}\n")
    
    # 3. Portkey AI Integration
    print("3. Portkey AI Integration:")
    portkey_api_key = os.getenv("PORTKEY_API_KEY")
    if portkey_api_key:
        try:
            portkey_integration = PortkeyExaIntegration(portkey_api_key, api_key)
            
            # Test research with LLM analysis
            research_result = portkey_integration.research_with_llm(
                "AI in healthcare", 
                detail_level="standard",
                use_llm_analysis=True
            )
            print(f"Portkey research: {research_result['success']}")
            if research_result['success']:
                print(f"Results: {research_result['results_count']}")
                if 'llm_analysis' in research_result:
                    print(f"LLM Analysis: {research_result['llm_analysis']['analysis'][:100]}...")
            
            # Test chat interface
            chat_response = portkey_integration.chat_with_research("What are the latest trends in AI?")
            print(f"Chat response: {chat_response[:100]}...\n")
            
        except Exception as e:
            print(f"Portkey integration failed: {e}")
    else:
        print("Portkey API key not found. Set PORTKEY_API_KEY environment variable.\n")
    
    # 4. Custom Agent
    print("4. Custom AI Agent:")
    agent = CustomAIAgent(api_key)
    
    # Test research
    research_result = agent.research_topic("AI in healthcare", "standard")
    print(f"Research result: {research_result[:200]}...\n")
    
    # Test similarity search
    similarity_result = agent.find_similar_content("https://example.com")
    print(f"Similarity result: {similarity_result[:200]}...\n")
    
    # 5. Direct tool usage
    print("5. Direct Tool Usage:")
    tool = ExaResearchTool(api_key=api_key)
    
    # Simple search
    result = tool.execute("Python programming tutorials", detail_level="minimal")
    print(f"Simple search: Found {len(result.results)} results")
    print(f"Summary: {result.summary[:100]}...\n")
    
    # Research mode
    result = tool.execute("analyze machine learning trends", mode="research")
    print(f"Research mode: {len(result.research_phases or [])} phases, {len(result.results)} results")
    
    # Cache stats
    stats = tool.get_cache_stats()
    print(f"Cache stats: {stats}")

if __name__ == "__main__":
    main()
