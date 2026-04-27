import pytest
from app.rag.retriever import TfidfRetriever, RAGRetriever


def test_tfidf_retriever_basic():
    docs = [
        {"id": "d1", "content": "喝水对健康很重要，每天需要喝足够的水", "metadata": {}},
        {"id": "d2", "content": "运动可以增强身体健康，每周至少运动三次", "metadata": {}},
        {"id": "d3", "content": "睡眠对健康至关重要，每天需要7-8小时睡眠", "metadata": {}},
    ]
    retriever = TfidfRetriever(top_k=2)
    retriever.fit(docs)

    results = retriever.search("喝水健康")
    assert len(results) > 0
    assert results[0]["id"] == "d1"


def test_tfidf_retriever_empty_docs():
    retriever = TfidfRetriever(top_k=2)
    retriever.fit([])
    results = retriever.search("任何查询")
    assert results == []


@pytest.mark.asyncio
async def test_rag_retriever_load_and_search():
    retriever = RAGRetriever(top_k=3)
    # initialize() will load seed knowledge
    await retriever.initialize()

    # Search for hydration-related query
    results = await retriever.retrieve("每天应该喝多少水")
    assert len(results) > 0
    # Should find k1 about water intake
    assert any("k1" == r["id"] for r in results)


@pytest.mark.asyncio
async def test_rag_retriever_bmi_query():
    retriever = RAGRetriever(top_k=3)
    await retriever.initialize()

    results = await retriever.retrieve("BMI正常范围是多少")
    assert len(results) > 0
    # Should find k4 about BMI
    assert any("k4" == r["id"] for r in results)
