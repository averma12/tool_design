#!/usr/bin/env python3
"""
Exa Research Tool - Quick Start Guide
Interactive setup and demonstration script
"""

import os
import sys
import time
from typing import Optional

def print_banner():
    """Print welcome banner"""
    print("=" * 60)
    print("🔍 Exa AI Research Tool - Quick Start")
    print("=" * 60)
    print("Following Anthropic's best practices for AI tool design")
    print("=" * 60)
    print()

def check_dependencies():
    """Check if required dependencies are available"""
    print("📦 Checking dependencies...")
    
    try:
        import requests
        print("✅ requests - OK")
    except ImportError:
        print("❌ requests - Missing")
        print("   Install with: pip install requests")
        return False
    
    try:
        from exa_tool import ExaResearchTool
        print("✅ exa_tool - OK")
    except ImportError:
        print("❌ exa_tool - Missing")
        print("   Make sure exa_tool.py is in the current directory")
        return False
    
    print()
    return True

def get_api_key() -> Optional[str]:
    """Get API key from user or environment"""
    print("🔑 Setting up API key...")
    
    # Check environment variable first
    api_key = os.getenv("EXA_API_KEY")
    if api_key:
        print("✅ Found EXA_API_KEY in environment")
        return api_key
    
    # Ask user for API key
    print("Please enter your Exa API key:")
    print("(You can get one at https://exa.ai)")
    print()
    
    api_key = input("API Key: ").strip()
    
    if not api_key:
        print("❌ No API key provided")
        return None
    
    # Ask if user wants to save it
    save_key = input("\nSave API key to environment? (y/n): ").strip().lower()
    if save_key in ['y', 'yes']:
        # Add to current session
        os.environ["EXA_API_KEY"] = api_key
        print("✅ API key saved for this session")
        
        # Show how to make it permanent
        print("\nTo make it permanent, add this to your shell profile:")
        print(f'export EXA_API_KEY="{api_key}"')
    
    return api_key

def demonstrate_basic_usage(tool):
    """Demonstrate basic tool usage"""
    print("\n🚀 Basic Usage Demo")
    print("-" * 30)
    
    # Simple search
    print("\n1. Simple Search:")
    print("   Query: 'latest AI breakthroughs'")
    
    try:
        result = tool.execute("latest AI breakthroughs", detail_level="minimal")
        print(f"   ✅ Found {len(result.results)} results")
        print(f"   📊 Confidence: {result.confidence:.2f}")
        print(f"   ⏱️  Execution time: {result.execution_time:.2f}s")
        print(f"   💾 Cache hit: {result.cache_hit}")
        
        if result.results:
            print(f"   📄 Top result: {result.results[0].title}")
            print(f"   🔗 URL: {result.results[0].url}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

def demonstrate_research_mode(tool):
    """Demonstrate research mode"""
    print("\n🔬 Research Mode Demo")
    print("-" * 30)
    
    print("\n2. Research Mode:")
    print("   Query: 'quantum computing applications'")
    
    try:
        result = tool.execute("quantum computing applications", mode="research", detail_level="standard")
        print(f"   ✅ Research completed")
        print(f"   📊 Total results: {len(result.results)}")
        print(f"   🔬 Research phases: {len(result.research_phases or [])}")
        
        if result.research_phases:
            print("   📋 Research phases:")
            for i, phase in enumerate(result.research_phases, 1):
                print(f"      {i}. {phase.phase}: {phase.results_count} results")
        
        if result.summary:
            print(f"   📝 Summary: {result.summary[:150]}...")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

def demonstrate_similarity_search(tool):
    """Demonstrate similarity search"""
    print("\n🔗 Similarity Search Demo")
    print("-" * 30)
    
    print("\n3. Similarity Search:")
    print("   URL: 'https://example.com' (demo URL)")
    
    try:
        result = tool.execute("https://example.com", mode="similarity")
        print(f"   ✅ Similarity search completed")
        print(f"   📊 Found {len(result.results)} similar results")
        
        if result.results:
            print("   🔗 Similar URLs:")
            for i, res in enumerate(result.results[:3], 1):
                print(f"      {i}. {res.title}")
                print(f"         {res.url}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

def demonstrate_scope_filters(tool):
    """Demonstrate scope filters"""
    print("\n🎯 Scope Filters Demo")
    print("-" * 30)
    
    print("\n4. Academic Search:")
    print("   Query: 'machine learning papers'")
    print("   Scope: arxiv.org, past year")
    
    try:
        from exa_tool import SearchScope
        
        scope = SearchScope(
            domains=["arxiv.org"],
            recency="past_year",
            category="academic"
        )
        
        result = tool.execute("machine learning papers", scope=scope, detail_level="standard")
        print(f"   ✅ Academic search completed")
        print(f"   📊 Found {len(result.results)} academic results")
        
        if result.results:
            print("   📚 Academic sources:")
            for i, res in enumerate(result.results[:3], 1):
                print(f"      {i}. {res.title}")
                print(f"         Domain: {res.domain}")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

def demonstrate_caching(tool):
    """Demonstrate caching functionality"""
    print("\n💾 Caching Demo")
    print("-" * 30)
    
    print("\n5. Cache Performance:")
    query = "Python programming tutorials"
    
    try:
        # First search
        print(f"   First search for: '{query}'")
        start_time = time.time()
        result1 = tool.execute(query, detail_level="minimal")
        first_time = time.time() - start_time
        print(f"   ⏱️  First search: {first_time:.3f}s (cache: {result1.cache_hit})")
        
        # Second search (should hit cache)
        print(f"   Second search for: '{query}'")
        start_time = time.time()
        result2 = tool.execute(query, detail_level="minimal")
        second_time = time.time() - start_time
        print(f"   ⏱️  Second search: {second_time:.3f}s (cache: {result2.cache_hit})")
        
        # Show cache stats
        stats = tool.get_cache_stats()
        print(f"   📊 Cache stats: {stats['valid_entries']} valid entries")
        
        if result2.cache_hit:
            speedup = first_time / second_time if second_time > 0 else float('inf')
            print(f"   🚀 Cache speedup: {speedup:.1f}x faster")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

def demonstrate_detail_levels(tool):
    """Demonstrate different detail levels"""
    print("\n📊 Detail Levels Demo")
    print("-" * 30)
    
    query = "artificial intelligence"
    
    try:
        for level in ["minimal", "standard", "comprehensive"]:
            print(f"\n   {level.capitalize()} detail level:")
            result = tool.execute(query, detail_level=level)
            print(f"   📊 Results: {len(result.results)}")
            print(f"   🎯 Tokens: {result.total_tokens}")
            
            if result.results:
                content_length = len(result.results[0].content)
                print(f"   📄 Content length: {content_length} chars")
    
    except Exception as e:
        print(f"   ❌ Error: {e}")

def show_integration_examples():
    """Show integration examples"""
    print("\n🔌 Integration Examples")
    print("-" * 30)
    
    print("\n6. Framework Integration:")
    print("   📁 See integration_examples.py for:")
    print("      - Claude/Anthropic integration")
    print("      - OpenAI GPT integration")
    print("      - Portkey AI integration")
    print("      - Custom AI agent")
    print("      - Streamlit web app")
    print("      - FastAPI REST API")
    print("   📁 See portkey_examples.py for:")
    print("      - Advanced Portkey AI research agent")
    print("      - LLM-powered analysis")
    print("      - Interactive chat interface")
    print("      - Batch research capabilities")

def show_next_steps():
    """Show next steps for users"""
    print("\n🎯 Next Steps")
    print("-" * 30)
    
    print("\n📚 Learn more:")
    print("   - Read README.md for complete documentation")
    print("   - Check test_exa_tool.py for usage examples")
    print("   - Explore integration_examples.py for framework integration")
    
    print("\n🛠️  Customize:")
    print("   - Adjust cache TTL: ExaResearchTool(cache_ttl=7200)")
    print("   - Set custom API key: ExaResearchTool(api_key='your_key')")
    print("   - Configure scope filters for targeted searches")
    
    print("\n🚀 Deploy:")
    print("   - Use in your AI applications")
    print("   - Integrate with your preferred framework")
    print("   - Scale with caching and error handling")

def interactive_demo(tool):
    """Interactive demo mode"""
    print("\n🎮 Interactive Demo")
    print("-" * 30)
    print("Try your own queries! (Type 'quit' to exit)")
    print()
    
    while True:
        try:
            query = input("🔍 Enter your search query: ").strip()
            
            if query.lower() in ['quit', 'exit', 'q']:
                break
            
            if not query:
                continue
            
            print(f"\n🔍 Searching for: '{query}'")
            print("⏳ Please wait...")
            
            # Auto-detect mode and execute
            result = tool.execute(query, detail_level="standard")
            
            print(f"\n✅ Search completed!")
            print(f"📊 Found {len(result.results)} results")
            print(f"🎯 Mode: {result.mode}")
            print(f"📈 Confidence: {result.confidence:.2f}")
            print(f"⏱️  Time: {result.execution_time:.2f}s")
            print(f"💾 Cache: {'Yes' if result.cache_hit else 'No'}")
            
            if result.summary:
                print(f"\n📝 Summary:")
                print(f"   {result.summary}")
            
            if result.results:
                print(f"\n📄 Top Results:")
                for i, res in enumerate(result.results[:3], 1):
                    print(f"   {i}. {res.title}")
                    print(f"      {res.url}")
                    if res.domain:
                        print(f"      Domain: {res.domain}")
                    print()
            
            print("-" * 50)
            
        except KeyboardInterrupt:
            print("\n\n👋 Goodbye!")
            break
        except Exception as e:
            print(f"\n❌ Error: {e}")
            print("Please try again...")

def main():
    """Main quickstart function"""
    print_banner()
    
    # Check dependencies
    if not check_dependencies():
        print("\n❌ Please install missing dependencies and try again")
        return
    
    # Get API key
    api_key = get_api_key()
    if not api_key:
        print("\n❌ API key required to continue")
        return
    
    # Initialize tool
    print("\n🔧 Initializing Exa Research Tool...")
    try:
        from exa_tool import ExaResearchTool
        tool = ExaResearchTool(api_key=api_key)
        print("✅ Tool initialized successfully")
    except Exception as e:
        print(f"❌ Failed to initialize tool: {e}")
        return
    
    # Run demonstrations
    print("\n🎬 Running demonstrations...")
    
    try:
        demonstrate_basic_usage(tool)
        demonstrate_research_mode(tool)
        demonstrate_similarity_search(tool)
        demonstrate_scope_filters(tool)
        demonstrate_caching(tool)
        demonstrate_detail_levels(tool)
        show_integration_examples()
        show_next_steps()
        
        # Ask if user wants interactive demo
        print("\n" + "=" * 60)
        interactive = input("🎮 Would you like to try the interactive demo? (y/n): ").strip().lower()
        
        if interactive in ['y', 'yes']:
            interactive_demo(tool)
        
        print("\n🎉 Quick start completed!")
        print("Happy researching with Exa AI! 🚀")
        
    except KeyboardInterrupt:
        print("\n\n👋 Demo interrupted. Goodbye!")
    except Exception as e:
        print(f"\n❌ Demo failed: {e}")
        print("Please check your API key and try again")

if __name__ == "__main__":
    main()
