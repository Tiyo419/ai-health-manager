import asyncio
from typing import List

import jieba
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer #把文本转成 TF-IDF 向量


class TfidfRetriever:
    """Local TF-IDF retriever for MVP (no Elasticsearch required)."""

    def __init__(self, top_k: int = 5):
        self.top_k = top_k
        self.vectorizer = TfidfVectorizer(
            tokenizer=self._tokenize,
            lowercase=False,#不要把字符转小写
            ngram_range=(1, 2),#既考虑单个词，也考虑连续两个词的组合。比如"高血压"会被分成"高/血压"，但加上 2-gram 后，"高血压"作为一个整体也会被记录。这能抓住更多语义。
        )
        self.documents: list[dict] = []
        self.tfidf_matrix = None

    def _tokenize(self, text: str) -> list[str]:
        return list(jieba.cut(text))

    def fit(self, documents: list[dict]) -> "TfidfRetriever":
        """Fit vectorizer on documents. documents: list of {id, content, metadata}."""
        if not documents:
            return self
        self.documents = documents
        contents = [doc["content"] for doc in documents]
        self.tfidf_matrix = self.vectorizer.fit_transform(contents)
        return self  #返回自己，这样可以链式调用 retriever.fit(docs).search(q)。

    def search(self, query: str) -> list[dict]:
        """Return top_k documents with score."""
        if not self.documents or self.tfidf_matrix is None:
            return []
        query_vec = self.vectorizer.transform([query])
        scores = (self.tfidf_matrix * query_vec.T).toarray().flatten()
        top_indices = np.argsort(scores)[::-1][: self.top_k]
        results = []
        for idx in top_indices:
            if scores[idx] <= 0:
                continue
            doc = self.documents[idx].copy()
            doc["score"] = float(scores[idx])
            results.append(doc)
        return results


class RAGRetriever:
    """Facade combining TF-IDF + seed knowledge base."""

    def __init__(self, top_k: int = 5):
        self.retriever = TfidfRetriever(top_k=top_k)
        self._initialized = False

    async def initialize(self):
        """Build index from seed knowledge base."""
        if self._initialized:
            return
        seed_docs = self._load_seed_knowledge()
        await asyncio.to_thread(self.retriever.fit, seed_docs)
        self._initialized = True

    def _load_seed_knowledge(self) -> list[dict]:
        """Load built-in health knowledge for MVP."""
        seed = [
            {
                "id": "k1",
                "content": "成年人每日推荐饮水量约为1500-2000毫升，约8杯水。运动量大或天气炎热时需适当增加。",
                "metadata": {"category": "nutrition", "topic": "hydration"},
            },
            {
                "id": "k2",
                "content": "成年人每晚推荐睡眠时间为7-9小时。长期睡眠不足会增加心血管疾病、糖尿病等慢性病风险。",
                "metadata": {"category": "lifestyle", "topic": "sleep"},
            },
            {
                "id": "k3",
                "content": "成年人每周推荐进行至少150分钟中等强度有氧运动，或75分钟高强度运动。可分散到每周3-5天完成。",
                "metadata": {"category": "exercise", "topic": "aerobic"},
            },
            {
                "id": "k4",
                "content": "BMI（身体质量指数）正常范围为18.5-23.9。低于18.5为偏瘦，24-27.9为超重，28及以上为肥胖。",
                "metadata": {"category": "health", "topic": "BMI"},
            },
            {
                "id": "k5",
                "content": "高血压定义为收缩压≥140mmHg和/或舒张压≥90mmHg。正常血压为收缩压<120mmHg且舒张压<80mmHg。",
                "metadata": {"category": "health", "topic": "blood_pressure"},
            },
            {
                "id": "k6",
                "content": "正常空腹血糖值为3.9-6.1mmol/L。空腹血糖≥7.0mmol/L或餐后2小时血糖≥11.1mmol/L可考虑糖尿病诊断。",
                "metadata": {"category": "health", "topic": "blood_sugar"},
            },
            {
                "id": "k7",
                "content": "膳食纤维每日推荐摄入量为25-30克。富含纤维的食物包括全谷物、豆类、蔬菜、水果等。",
                "metadata": {"category": "nutrition", "topic": "fiber"},
            },
            {
                "id": "k8",
                "content": "成年人每日蛋白质推荐摄入量为每公斤体重0.8-1.2克。运动人群可适当增加至1.2-2.0克/公斤体重。",
                "metadata": {"category": "nutrition", "topic": "protein"},
            },
        ]
        return seed

    async def retrieve(self, query: str) -> list[dict]:
        """Search knowledge base. Returns list of {id, content, metadata, score}."""
        if not self._initialized:
            await self.initialize()
        return await asyncio.to_thread(self.retriever.search, query)


rag_retriever = RAGRetriever()
