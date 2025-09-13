#!/usr/bin/env python3
"""
Portkey AI Integration Examples for Exa Research Tool
Demonstrates how to use Portkey AI with Exa for enhanced research capabilities
"""

import os
import json
from datetime import datetime
from typing import Dict, Any, List, Optional
from exa_tool import ExaResearchTool, SearchScope, ExaResponse

try:
    from portkey_ai import Portkey
    PORTKEY_AVAILABLE = True
except ImportError:
    PORTKEY_AVAILABLE = False
    print("Portkey AI not available. Install with: pip install portkey-ai")

class PortkeyExaResearchAgent:
    """
    Advanced research agent combining Exa AI search with Portkey AI LLM capabilities
    """
    
    def __init__(self, portkey_api_key: str, exa_api_key: str, model: str = "gpt-3.5-turbo"):
        """
        Initialize the research agent
        
        Args:
            portkey_api_key: Your Portkey API key
            exa_api_key: Your Exa API key
            model: LLM model to use (default: gpt-3.5-turbo)
        """
        if not PORTKEY_AVAILABLE:
            raise ImportError("Portkey AI is required. Install with: pip install portkey-ai")
        
        self.portkey = Portkey(api_key=portkey_api_key)
        self.exa_tool = ExaResearchTool(api_key=exa_api_key)
        self.model = model
        self.conversation_history = []
    
    def research_with_analysis(self, query: str, detail_level: str = "standard", 
                             mode: str = None, analysis_type: str = "comprehensive") -> Dict[str, Any]:
        """
        Conduct research and provide AI analysis
        
        Args:
            query: Research query
            detail_level: Exa detail level
            mode: Search mode
            analysis_type: Type of analysis (quick, comprehensive, technical)
        
        Returns:
            Dictionary with research results and AI analysis
        """
        try:
            # Conduct Exa research
            exa_result = self.exa_tool.execute(
                query=query,
                mode=mode,
                detail_level=detail_level
            )
            
            # Generate AI analysis
            analysis = self._generate_analysis(query, exa_result, analysis_type)
            
            return {
                "success": True,
                "query": query,
                "exa_results": {
                    "mode": exa_result.mode,
                    "results_count": len(exa_result.results),
                    "summary": exa_result.summary,
                    "confidence": exa_result.confidence,
                    "execution_time": exa_result.execution_time,
                    "cache_hit": exa_result.cache_hit
                },
                "ai_analysis": analysis,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "query": query
            }
    
    def _generate_analysis(self, query: str, exa_result: ExaResponse, analysis_type: str) -> Dict[str, Any]:
        """Generate AI analysis based on research results"""
        try:
            # Prepare context
            context = self._prepare_analysis_context(exa_result)
            
            # Create analysis prompt based on type
            if analysis_type == "quick":
                prompt = self._create_quick_analysis_prompt(query, context)
            elif analysis_type == "technical":
                prompt = self._create_technical_analysis_prompt(query, context)
            else:  # comprehensive
                prompt = self._create_comprehensive_analysis_prompt(query, context)
            
            # Call LLM through Portkey
            response = self.portkey.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": prompt}],
                max_tokens=1500 if analysis_type == "comprehensive" else 800,
                temperature=0.3
            )
            
            return {
                "type": analysis_type,
                "analysis": response.choices[0].message.content,
                "model_used": self.model,
                "tokens_used": response.usage.total_tokens if hasattr(response, 'usage') else None,
                "confidence": self._assess_analysis_confidence(exa_result)
            }
            
        except Exception as e:
            return {
                "type": analysis_type,
                "error": f"Analysis failed: {str(e)}",
                "model_used": self.model
            }
    
    def _prepare_analysis_context(self, exa_result: ExaResponse) -> str:
        """Prepare context for AI analysis"""
        context_parts = []
        
        # Add summary
        if exa_result.summary:
            context_parts.append(f"Research Summary: {exa_result.summary}")
        
        # Add key metrics
        context_parts.append(f"\nResearch Metrics:")
        context_parts.append(f"- Results Found: {len(exa_result.results)}")
        context_parts.append(f"- Confidence Score: {exa_result.confidence:.2f}")
        context_parts.append(f"- Execution Time: {exa_result.execution_time:.2f}s")
        context_parts.append(f"- Cache Hit: {exa_result.cache_hit}")
        
        # Add research phases if available
        if exa_result.research_phases:
            context_parts.append(f"\nResearch Phases ({len(exa_result.research_phases)}):")
            for phase in exa_result.research_phases:
                context_parts.append(f"- {phase.phase}: {phase.results_count} results (confidence: {phase.confidence:.2f})")
        
        # Add top results
        context_parts.append(f"\nTop Research Results:")
        for i, result in enumerate(exa_result.results[:8], 1):
            context_parts.append(f"\n{i}. {result.title}")
            context_parts.append(f"   URL: {result.url}")
            if result.domain:
                context_parts.append(f"   Domain: {result.domain}")
            if result.published_date:
                context_parts.append(f"   Published: {result.published_date}")
            if result.relevance_score:
                context_parts.append(f"   Relevance: {result.relevance_score:.2f}")
            context_parts.append(f"   Content: {result.content[:400]}...")
        
        return "\n".join(context_parts)
    
    def _create_quick_analysis_prompt(self, query: str, context: str) -> str:
        """Create prompt for quick analysis"""
        return f"""
        Based on the research results for "{query}", provide a quick analysis:
        
        {context}
        
        Please provide:
        1. Key findings (3-5 bullet points)
        2. Main trends or patterns
        3. Overall assessment
        
        Keep it concise and actionable.
        """
    
    def _create_technical_analysis_prompt(self, query: str, context: str) -> str:
        """Create prompt for technical analysis"""
        return f"""
        Based on the research results for "{query}", provide a technical analysis:
        
        {context}
        
        Please provide:
        1. Technical insights and methodologies
        2. Data quality and reliability assessment
        3. Technical limitations or gaps
        4. Recommendations for further technical research
        5. Implementation considerations
        
        Focus on technical aspects and scientific rigor.
        """
    
    def _create_comprehensive_analysis_prompt(self, query: str, context: str) -> str:
        """Create prompt for comprehensive analysis"""
        return f"""
        Based on the research results for "{query}", provide a comprehensive analysis:
        
        {context}
        
        Please provide:
        1. Executive Summary
        2. Key Insights and Findings
        3. Trends and Patterns Analysis
        4. Strengths and Limitations
        5. Implications and Impact
        6. Recommendations and Next Steps
        7. Risk Assessment
        8. Conclusion
        
        Provide a thorough, well-structured analysis suitable for decision-making.
        """
    
    def _assess_analysis_confidence(self, exa_result: ExaResponse) -> float:
        """Assess confidence in the analysis based on research quality"""
        base_confidence = exa_result.confidence or 0.5
        
        # Adjust based on result count
        result_factor = min(1.0, len(exa_result.results) / 10.0)
        
        # Adjust based on research phases
        phase_factor = 1.0
        if exa_result.research_phases:
            phase_factor = min(1.0, len(exa_result.research_phases) / 3.0)
        
        # Adjust based on cache hit (cached results might be stale)
        cache_factor = 0.9 if exa_result.cache_hit else 1.0
        
        return min(0.95, base_confidence * result_factor * phase_factor * cache_factor)
    
    def generate_research_report(self, query: str, detail_level: str = "comprehensive", 
                               analysis_type: str = "comprehensive") -> str:
        """Generate a complete research report"""
        try:
            result = self.research_with_analysis(query, detail_level, "research", analysis_type)
            
            if not result["success"]:
                return f"Research failed: {result.get('error', 'Unknown error')}"
            
            # Generate report
            report_parts = [
                f"# Research Report: {query}",
                f"Generated: {result['timestamp']}",
                f"Analysis Type: {analysis_type.title()}",
                "",
                "## Executive Summary",
                result["exa_results"]["summary"] or "No summary available",
                "",
                "## Research Metrics",
                f"- Results Found: {result['exa_results']['results_count']}",
                f"- Confidence: {result['exa_results']['confidence']:.2f}",
                f"- Execution Time: {result['exa_results']['execution_time']:.2f}s",
                f"- Cache Hit: {result['exa_results']['cache_hit']}",
                ""
            ]
            
            # Add AI analysis
            if "ai_analysis" in result and "analysis" in result["ai_analysis"]:
                report_parts.extend([
                    "## AI Analysis",
                    result["ai_analysis"]["analysis"],
                    ""
                ])
            
            # Add metadata
            if "ai_analysis" in result:
                analysis = result["ai_analysis"]
                report_parts.extend([
                    "## Analysis Metadata",
                    f"- Model Used: {analysis.get('model_used', 'Unknown')}",
                    f"- Tokens Used: {analysis.get('tokens_used', 'Unknown')}",
                    f"- Analysis Confidence: {analysis.get('confidence', 0):.2f}",
                    ""
                ])
            
            return "\n".join(report_parts)
            
        except Exception as e:
            return f"Report generation failed: {str(e)}"
    
    def chat_research(self, message: str, conversation_history: List[Dict] = None) -> str:
        """Interactive chat interface with research capabilities"""
        try:
            # Determine if research is needed
            research_indicators = [
                "research", "find", "search", "analyze", "investigate", 
                "look up", "what is", "tell me about", "explain", "study"
            ]
            
            needs_research = any(indicator in message.lower() for indicator in research_indicators)
            
            if needs_research:
                # Extract research query
                research_query = self._extract_research_query(message)
                
                # Conduct research with analysis
                research_result = self.research_with_analysis(
                    query=research_query,
                    detail_level="standard",
                    analysis_type="quick"
                )
                
                if research_result["success"]:
                    context = f"Based on my research: {research_result['exa_results']['summary']}"
                    if "ai_analysis" in research_result and "analysis" in research_result["ai_analysis"]:
                        context += f"\n\nAnalysis: {research_result['ai_analysis']['analysis']}"
                else:
                    context = "I encountered an error while researching. Let me try to help with what I know."
            else:
                context = "I'm here to help! I can conduct research on topics you're interested in."
            
            # Generate conversational response
            messages = [
                {
                    "role": "system", 
                    "content": "You are a helpful AI research assistant. Provide conversational, helpful responses based on the research context provided. Be friendly and informative."
                }
            ]
            
            # Add conversation history
            if conversation_history:
                messages.extend(conversation_history[-6:])  # Keep last 6 messages
            
            messages.append({
                "role": "user", 
                "content": f"Context: {context}\n\nUser message: {message}"
            })
            
            response = self.portkey.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=600,
                temperature=0.7
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"I apologize, but I encountered an error: {str(e)}"
    
    def _extract_research_query(self, message: str) -> str:
        """Extract research query from user message"""
        message_lower = message.lower()
        
        # Remove common question words and phrases
        question_phrases = [
            "what is", "tell me about", "can you find", "search for", 
            "research", "analyze", "investigate", "look up", "explain", "study"
        ]
        
        for phrase in question_phrases:
            if phrase in message_lower:
                return message.replace(phrase, "").strip()
        
        return message.strip()
    
    def batch_research(self, queries: List[str], detail_level: str = "standard") -> List[Dict[str, Any]]:
        """Conduct research on multiple queries"""
        results = []
        
        for query in queries:
            print(f"Researching: {query}")
            result = self.research_with_analysis(query, detail_level)
            results.append(result)
        
        return results
    
    def compare_topics(self, topic1: str, topic2: str, detail_level: str = "standard") -> str:
        """Compare two topics using research and AI analysis"""
        try:
            # Research both topics
            result1 = self.research_with_analysis(topic1, detail_level)
            result2 = self.research_with_analysis(topic2, detail_level)
            
            if not result1["success"] or not result2["success"]:
                return "Failed to research one or both topics for comparison."
            
            # Create comparison prompt
            comparison_prompt = f"""
            Compare these two research topics based on the following data:
            
            Topic 1: {topic1}
            Results: {result1['exa_results']['results_count']} found
            Summary: {result1['exa_results']['summary']}
            
            Topic 2: {topic2}
            Results: {result2['exa_results']['results_count']} found
            Summary: {result2['exa_results']['summary']}
            
            Please provide a structured comparison covering:
            1. Key similarities
            2. Key differences
            3. Relative strengths and weaknesses
            4. Market/industry positioning
            5. Future outlook comparison
            """
            
            response = self.portkey.chat.completions.create(
                model=self.model,
                messages=[{"role": "user", "content": comparison_prompt}],
                max_tokens=1000,
                temperature=0.3
            )
            
            return response.choices[0].message.content
            
        except Exception as e:
            return f"Comparison failed: {str(e)}"

def main():
    """Example usage of Portkey AI integration"""
    if not PORTKEY_AVAILABLE:
        print("Portkey AI not available. Install with: pip install portkey-ai")
        return
    
    # Check for API keys
    portkey_api_key = os.getenv("PORTKEY_API_KEY")
    exa_api_key = os.getenv("EXA_API_KEY")
    
    if not portkey_api_key or not exa_api_key:
        print("Please set PORTKEY_API_KEY and EXA_API_KEY environment variables")
        return
    
    print("=== Portkey AI + Exa Research Agent Demo ===\n")
    
    # Initialize agent
    agent = PortkeyExaResearchAgent(portkey_api_key, exa_api_key)
    
    # Example 1: Quick research with analysis
    print("1. Quick Research with Analysis:")
    result = agent.research_with_analysis(
        "latest AI breakthroughs in healthcare",
        detail_level="standard",
        analysis_type="quick"
    )
    
    if result["success"]:
        print(f"✅ Research completed: {result['exa_results']['results_count']} results")
        print(f"📊 Confidence: {result['exa_results']['confidence']:.2f}")
        if "ai_analysis" in result:
            print(f"🤖 AI Analysis: {result['ai_analysis']['analysis'][:200]}...")
    else:
        print(f"❌ Research failed: {result.get('error')}")
    
    print("\n" + "="*50 + "\n")
    
    # Example 2: Comprehensive research report
    print("2. Comprehensive Research Report:")
    report = agent.generate_research_report(
        "quantum computing applications in medicine",
        detail_level="comprehensive",
        analysis_type="technical"
    )
    print(f"📄 Report generated ({len(report)} characters)")
    print(f"Preview: {report[:300]}...")
    
    print("\n" + "="*50 + "\n")
    
    # Example 3: Interactive chat
    print("3. Interactive Chat:")
    chat_response = agent.chat_research("What are the latest trends in machine learning?")
    print(f"💬 Chat response: {chat_response[:200]}...")
    
    print("\n" + "="*50 + "\n")
    
    # Example 4: Topic comparison
    print("4. Topic Comparison:")
    comparison = agent.compare_topics("artificial intelligence", "machine learning")
    print(f"⚖️ Comparison: {comparison[:200]}...")
    
    print("\n" + "="*50 + "\n")
    
    # Example 5: Batch research
    print("5. Batch Research:")
    topics = ["Python programming", "JavaScript development", "Data science"]
    batch_results = agent.batch_research(topics, detail_level="minimal")
    
    for i, result in enumerate(batch_results):
        if result["success"]:
            print(f"✅ {topics[i]}: {result['exa_results']['results_count']} results")
        else:
            print(f"❌ {topics[i]}: Failed")

if __name__ == "__main__":
    main()
