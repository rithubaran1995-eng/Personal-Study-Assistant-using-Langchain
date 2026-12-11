import json
import unittest

from src.assistant import create_study_tools


class FakePipeline:
    def __init__(self):
        self.search_results = [
            {
                "text": "Plants use sunlight to make food.",
                "source": "biology.pdf",
                "page": 3,
                "distance": 0.1,
            }
        ]
        self.documents = [
            {
                "filename": "biology.pdf",
                "page_count": 8,
                "chunk_count": 12,
            }
        ]
        self.searched_query = None

    def search(self, query):
        self.searched_query = query
        return self.search_results

    def get_documents(self):
        return self.documents


class StudyAgentToolTests(unittest.TestCase):
    def setUp(self):
        self.pipeline = FakePipeline()
        self.tools = create_study_tools(self.pipeline)

    def test_search_tool_returns_grounded_excerpts_and_citations(self):
        tool = next(
            tool
            for tool in self.tools
            if tool.name == "search_study_materials"
        )

        result = json.loads(tool.invoke({"query": "photosynthesis"}))

        self.assertEqual(self.pipeline.searched_query, "photosynthesis")
        self.assertEqual(result[0]["source"], "biology.pdf")
        self.assertEqual(result[0]["page"], 3)
        self.assertEqual(
            result[0]["text"],
            "Plants use sunlight to make food.",
        )

    def test_document_catalog_tool_returns_document_metadata(self):
        tool = next(
            tool
            for tool in self.tools
            if tool.name == "list_study_documents"
        )

        result = json.loads(tool.invoke({}))

        self.assertEqual(
            result,
            [{"filename": "biology.pdf", "pages": 8, "chunks": 12}],
        )

    def test_search_tool_returns_empty_list_when_no_documents_match(self):
        self.pipeline.search_results = []
        tool = next(
            tool
            for tool in self.tools
            if tool.name == "search_study_materials"
        )

        self.assertEqual(json.loads(tool.invoke({"query": "unmatched"})), [])


if __name__ == "__main__":
    unittest.main()
