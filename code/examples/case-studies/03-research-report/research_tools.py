"""
Mock research tools for the Research Report Generator.

Simulates search engines, content fetching, summarization,
and fact-checking tools that a real research agent would use.
"""

from typing import Dict, List
import hashlib


# Mock knowledge base for demonstration
KNOWLEDGE_BASE = {
    "ai safety": {
        "overview": """AI safety research focuses on ensuring
artificial intelligence systems behave as intended and
remain beneficial to humanity. Key areas include alignment,
robustness, interpretability, and governance.""",
        "key_findings": """Major developments in 2024 include:
1) Improved constitutional AI methods for value alignment,
2) Advances in mechanistic interpretability revealing
neural network internal representations,
3) New frameworks for AI governance and regulation,
4) Enhanced robustness testing for large language models,
5) Progress in scalable oversight techniques.""",
        "challenges": """Current challenges include the alignment
problem, emergent capabilities in large models, difficulty
in specifying human values formally, measurement of AI
system safety, and coordination among AI developers.""",
        "organizations": """Leading organizations include
OpenAI Safety Team, Anthropic, DeepMind Safety, MIRI,
Center for AI Safety, Future of Humanity Institute,
and AI Safety Initiative.""",
        "future": """Future directions include developing
better interpretability tools, scaling alignment techniques,
creating comprehensive safety benchmarks, establishing
global coordination mechanisms, and preparing for
transformative AI.""",
    },
    "climate change": {
        "overview": """Climate change mitigation encompasses
technologies and strategies to reduce greenhouse gas
emissions and limit global temperature rise. Solutions span
renewable energy, carbon capture, and sustainable practices
across industries.""",
        "technologies": """Key mitigation technologies include:
1) Solar and wind power generation,
2) Battery storage and grid modernization,
3) Direct air capture and carbon sequestration,
4) Green hydrogen production,
5) Electric vehicles and sustainable transport,
6) Energy-efficient buildings and industrial processes.""",
        "progress": """Recent progress includes cost parity
for renewables, scaling of battery technology, improved
efficiency of carbon capture, growth in EV adoption,
and international policy commitments.""",
        "barriers": """Implementation barriers include high
upfront costs, infrastructure requirements, political
resistance, coordination challenges, and technical
limitations of current solutions.""",
        "future": """Future outlook includes continued cost
reduction, technology breakthroughs in storage and capture,
policy acceleration, and system-wide transformation of
energy infrastructure.""",
    },
    "quantum computing": {
        "overview": """Quantum computing harnesses quantum
mechanical phenomena to perform computations impossible
for classical computers. Current focus is on achieving
quantum advantage for practical applications.""",
        "applications": """Potential applications include
cryptography, drug discovery, materials science,
optimization problems, financial modeling, and
artificial intelligence.""",
        "progress": """Recent advances include error
correction improvements, increased qubit counts, longer
coherence times, and demonstrations of quantum advantage
in specific tasks.""",
        "challenges": """Key challenges are error rates,
scalability, maintaining quantum states, and developing
practical algorithms for quantum hardware.""",
    },
    "machine learning": {
        "overview": """Machine learning enables computers to
learn from data without explicit programming. Deep learning
has revolutionized fields from computer vision to natural
language processing.""",
        "trends": """Current trends include foundation models,
multimodal learning, efficient architectures, federated
learning, and responsible AI development.""",
        "applications": """Applications span healthcare
diagnostics, autonomous systems, language translation,
scientific discovery, creative tools, and decision
support systems.""",
    },
}


def search_tool(query: str) -> str:
    """
    Mock search tool simulating web search.

    Args:
        query: Search query

    Returns:
        Search results as text
    """
    query_lower = query.lower()

    # Find relevant knowledge
    results = []

    for topic, content_dict in KNOWLEDGE_BASE.items():
        if topic in query_lower:
            # Add matching content
            for key, value in content_dict.items():
                if key in query_lower or topic in query_lower:
                    results.append(
                        f"[Source: Research Database - "
                        f"{topic}/{key}]\n{value}"
                    )

    # Check for general keywords
    keywords = {
        "overview": ["introduction", "overview", "background"],
        "key_findings": ["findings", "results", "discoveries"],
        "challenges": ["challenges", "problems", "issues"],
        "future": ["future", "outlook", "directions"],
        "progress": ["progress", "advances", "developments"],
        "applications": ["applications", "uses", "examples"],
    }

    for section, terms in keywords.items():
        if any(term in query_lower for term in terms):
            for topic, content_dict in KNOWLEDGE_BASE.items():
                if section in content_dict:
                    results.append(
                        f"[Source: {topic.title()} Research - "
                        f"{section}]\n{content_dict[section]}"
                    )

    if results:
        return "\n\n".join(results[:3])  # Top 3 results
    else:
        return (
            f"Found general information about: {query}. "
            "Multiple sources available covering recent "
            "developments and research findings."
        )


def fetch_content_tool(url: str) -> str:
    """
    Mock content fetching tool.

    Args:
        url: URL to fetch (simulated)

    Returns:
        Content from URL
    """
    # Simulate fetching based on URL pattern
    url_lower = url.lower()

    # Generate consistent content based on URL
    url_hash = hashlib.md5(url.encode()).hexdigest()[:8]

    if "arxiv" in url_lower or "paper" in url_lower:
        return f"""[Fetched from {url}]

Abstract: This paper presents novel findings in the field,
demonstrating significant advances through rigorous
experimental methodology. Results show improvement over
baseline approaches with statistical significance.

Key Contributions:
- Novel theoretical framework
- Empirical validation on benchmarks
- Practical implementation insights

Conclusions: The work opens new directions for future
research and has implications for real-world applications.

[Document ID: {url_hash}]"""

    elif "news" in url_lower or "article" in url_lower:
        return f"""[Fetched from {url}]

Recent developments in the field have attracted significant
attention from researchers and practitioners. Experts
suggest these advances could have far-reaching implications
for industry and society.

Multiple organizations are investing in this area, with
collaborative efforts underway to address key challenges
and accelerate progress.

[Article ID: {url_hash}]"""

    else:
        return f"""[Fetched from {url}]

Content summary: Detailed information about the topic,
including background, current state, and future outlook.
Multiple perspectives from domain experts and researchers.

[Source ID: {url_hash}]"""


def summarize_tool(text: str) -> str:
    """
    Mock summarization tool.

    Args:
        text: Text to summarize

    Returns:
        Summary of text
    """
    # Simple mock: return first 200 chars + ellipsis
    if len(text) <= 200:
        return text

    # Extract first sentence or two
    sentences = text.split(". ")
    summary_parts = []
    char_count = 0

    for sentence in sentences:
        if char_count + len(sentence) > 200:
            break
        summary_parts.append(sentence)
        char_count += len(sentence)

    summary = ". ".join(summary_parts)

    if not summary.endswith("."):
        summary += "."

    summary += (
        " [Summary of longer content covering "
        "additional details and findings]"
    )

    return summary


def fact_check_tool(claim: str) -> str:
    """
    Mock fact-checking tool.

    Args:
        claim: Claim to verify

    Returns:
        Verification result
    """
    claim_lower = claim.lower()

    # Mock verification based on keywords
    verified_keywords = [
        "ai safety",
        "climate change",
        "research",
        "2024",
        "quantum computing",
        "machine learning",
        "renewable energy",
        "carbon capture",
    ]

    unverified_keywords = [
        "completely solved",
        "impossible",
        "never",
        "100%",
        "absolutely",
    ]

    if any(keyword in claim_lower for keyword in unverified_keywords):
        return (
            "UNCERTAIN: Claim contains absolute statements "
            "that may require more nuance. Recommend "
            "qualifying language."
        )

    if any(keyword in claim_lower for keyword in verified_keywords):
        return (
            "VERIFIED: Claim aligns with current research "
            "consensus and available evidence from multiple "
            "sources."
        )

    return (
        "PLAUSIBLE: Claim appears reasonable but should "
        "be verified with additional authoritative sources "
        "for specific details."
    )


# Additional utility functions


def get_sources_for_topic(topic: str) -> List[str]:
    """
    Get mock source URLs for a topic.

    Args:
        topic: Research topic

    Returns:
        List of mock URLs
    """
    topic_lower = topic.lower()

    sources = [
        f"https://arxiv.org/abs/2024.{topic_lower[:10]}",
        f"https://research.journal.org/{topic_lower}/2024",
        f"https://conference.ai/proceedings/{topic_lower}",
        f"https://nature.com/articles/{topic_lower}-2024",
    ]

    return sources


def get_statistics_for_topic(topic: str) -> Dict[str, str]:
    """
    Get mock statistics for a topic.

    Args:
        topic: Research topic

    Returns:
        Dictionary of statistics
    """
    topic_lower = topic.lower()

    stats = {
        "publications_2024": "1,200+",
        "research_groups": "50+",
        "funding_millions": "$500M+",
        "key_breakthroughs": "5-7",
    }

    if "ai" in topic_lower or "machine" in topic_lower:
        stats.update(
            {
                "models_released": "200+",
                "parameters_billions": "1T+",
                "compute_petaflops": "10K+",
            }
        )

    elif "climate" in topic_lower:
        stats.update(
            {
                "co2_reduction_gt": "2.5",
                "renewable_capacity_gw": "500+",
                "countries_committed": "150+",
            }
        )

    return stats
